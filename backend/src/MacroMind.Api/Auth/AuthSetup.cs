using System.Threading.RateLimiting;
using MacroMind.Application.Auth;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Cors.Infrastructure;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Tokens;

namespace MacroMind.Api.Auth;

internal static class AuthSetup
{
    private const string BrowserPolicy = "ConfiguredBrowserOrigins";
    private static readonly PathString AuthPath = new("/api/auth");

    public static void AddMacroMindAuth(this IServiceCollection services)
    {
        services.AddOptions<AuthOptions>().BindConfiguration("Auth")
            .Validate(AuthOptions.HasSafeKey, "Configure Auth:SigningKeyBase64 with a random base64 key of at least 32 bytes.")
            .Validate(o => AuthOptions.IsIdentifier(o.Issuer) && AuthOptions.IsIdentifier(o.Audience),
                "Configure exact Auth:Issuer and Auth:Audience values.")
            .Validate(o => o.AllowedOrigins.Length > 0 && o.AllowedOrigins.All(AuthOptions.IsExactOrigin),
                "Configure Auth:AllowedOrigins as exact HTTP(S) origins without paths or wildcards.")
            .ValidateOnStart();

        services.AddSingleton<AccessTokens>();
        services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme).AddJwtBearer();
        services.AddOptions<JwtBearerOptions>(JwtBearerDefaults.AuthenticationScheme)
            .Configure<IOptions<AuthOptions>>((bearer, configured) =>
            {
                var auth = configured.Value;
                bearer.MapInboundClaims = false;
                bearer.IncludeErrorDetails = false;
                bearer.SaveToken = false;
                bearer.TokenValidationParameters = new TokenValidationParameters
                {
                    RequireSignedTokens = true,
                    ValidateIssuerSigningKey = true,
                    IssuerSigningKey = new SymmetricSecurityKey(auth.DecodeKey()),
                    ValidAlgorithms = [SecurityAlgorithms.HmacSha256],
                    ValidateIssuer = true,
                    ValidIssuer = auth.Issuer,
                    ValidateAudience = true,
                    ValidAudience = auth.Audience,
                    IgnoreTrailingSlashWhenValidatingAudience = false,
                    AudienceValidator = (audiences, _, _) =>
                        audiences is not null && audiences.SequenceEqual([auth.Audience!], StringComparer.Ordinal),
                    RequireExpirationTime = true,
                    ValidateLifetime = true,
                    ClockSkew = TimeSpan.Zero
                };
                bearer.Events = new JwtBearerEvents
                {
                    OnMessageReceived = context =>
                    {
                        if (context.HttpContext.GetEndpoint()?.Metadata.GetMetadata<IAllowAnonymous>() is not null)
                            context.NoResult();
                        return Task.CompletedTask;
                    },
                    OnTokenValidated = ValidateSessionAsync
                };
            });

        services.AddAuthorizationBuilder().AddPolicy(SubjectAuthorization.Policy, policy =>
            policy.AddAuthenticationSchemes(JwtBearerDefaults.AuthenticationScheme)
                .RequireAuthenticatedUser().RequireAssertion(context => context.User.TryGetSubject(out _)));

        services.AddCors();
        services.AddOptions<CorsOptions>().Configure<IOptions<AuthOptions>>((cors, auth) =>
            cors.AddPolicy(BrowserPolicy, policy => policy
                .SetIsOriginAllowed(origin => auth.Value.AllowedOrigins.Contains(origin, StringComparer.Ordinal))
                .WithMethods(HttpMethods.Get, HttpMethods.Post)
                .WithHeaders("Authorization", "Content-Type")));

        services.AddRateLimiter(options =>
        {
            options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
            options.AddPolicy("auth-register", context => Limit(context, 3));
            options.AddPolicy("auth-login", context => Limit(context, 5));
            options.AddPolicy("auth-refresh", context => Limit(context, 12));
        });
    }

    public static void UseAuthResponseHeaders(this WebApplication app) =>
        app.Use((context, next) =>
        {
            if (context.Request.Path.StartsWithSegments(AuthPath))
            {
                context.Response.OnStarting(() =>
                {
                    context.Response.Headers.CacheControl = "no-store";
                    return Task.CompletedTask;
                });
            }
            return next(context);
        });

    public static void UseMacroMindAuth(this WebApplication app)
    {
        app.UseRouting();
        app.Use(async (context, next) =>
        {
            if (context.Request.Path.StartsWithSegments(AuthPath) &&
                context.Request.Headers.TryGetValue("Origin", out var origins) &&
                (origins.Count != 1 || !context.RequestServices.GetRequiredService<IOptions<AuthOptions>>()
                    .Value.AllowedOrigins.Contains(origins[0], StringComparer.Ordinal)))
            {
                context.Response.StatusCode = StatusCodes.Status403Forbidden;
                return;
            }
            await next(context);
        });
        app.UseCors(BrowserPolicy);
        app.UseRateLimiter();
        app.UseAuthentication();
        app.UseAuthorization();
    }

    private static RateLimitPartition<string> Limit(HttpContext context, int permits)
    {
        var ip = context.Connection.RemoteIpAddress;
        if (ip?.IsIPv4MappedToIPv6 == true)
            ip = ip.MapToIPv4();

        return RateLimitPartition.GetFixedWindowLimiter(ip?.ToString() ?? "unknown", _ => new()
        {
            PermitLimit = permits,
            Window = TimeSpan.FromMinutes(1),
            QueueLimit = 0,
            AutoReplenishment = true
        });
    }

    private static async Task ValidateSessionAsync(TokenValidatedContext context)
    {
        if (!context.Principal.TryGetSubject(out var subject))
        {
            context.Fail("Invalid authentication subject.");
            return;
        }

        try
        {
            var sessions = context.HttpContext.RequestServices.GetRequiredService<IAuthSessionStore>();
            if (!await sessions.IsActiveAsync(subject, context.HttpContext.RequestAborted))
                context.Fail("Inactive authentication session.");
        }
        catch (AuthDependencyUnavailableException)
        {
            context.Fail("Authentication session unavailable.");
        }
    }
}
