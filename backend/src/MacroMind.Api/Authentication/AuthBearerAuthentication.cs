using MacroMind.Api.Auth;
using MacroMind.Application.Auth;
using MacroMind.Infrastructure.Options;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using Microsoft.AspNetCore.Authorization;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.Tokens;

namespace MacroMind.Api.Authentication;

internal static class AuthBearerAuthentication
{
    public static void AddAuthBearer(this IServiceCollection services)
    {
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
