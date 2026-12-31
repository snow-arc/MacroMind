using MacroMind.Api.Auth;
using MacroMind.Infrastructure.Options;
using Microsoft.AspNetCore.Cors.Infrastructure;
using Microsoft.Extensions.Options;

namespace MacroMind.Api.Extensions;

internal static class ProfileHttpPolicy
{
    internal const string Path = "/api/profile";
    internal const string BrowserPolicy = "ProfileBrowserOrigins";

    public static void AddProfileCors(this IServiceCollection services) =>
        services.AddOptions<CorsOptions>().Configure<IOptions<AuthOptions>>((cors, auth) =>
            cors.AddPolicy(BrowserPolicy, policy => policy
                .SetIsOriginAllowed(origin => auth.Value.AllowedOrigins.Contains(origin, StringComparer.Ordinal))
                .WithMethods(HttpMethods.Get, HttpMethods.Put)
                .WithHeaders("Authorization", "Content-Type")));

    public static void UseProfileResponseHeadersAndOriginGuard(this WebApplication app) =>
        app.Use((context, next) =>
        {
            if (!context.Request.Path.StartsWithSegments(Path))
                return next(context);

            context.Response.OnStarting(() =>
            {
                context.Response.Headers.CacheControl = "no-store";
                return Task.CompletedTask;
            });
            if (!context.Request.Headers.TryGetValue("Origin", out var origins) ||
                (origins.Count == 1 && context.RequestServices.GetRequiredService<IOptions<AuthOptions>>()
                    .Value.AllowedOrigins.Contains(origins[0], StringComparer.Ordinal)))
                return next(context);

            context.Response.StatusCode = StatusCodes.Status403Forbidden;
            return Task.CompletedTask;
        });

    public static void MapProfileOptions(this WebApplication app) =>
        // Keep plain OPTIONS and preflights on the existing anonymous, policy-bound route.
        app.MapMethods(Path, [HttpMethods.Options], () => Results.NoContent())
            .WithTags("Profiles").RequireAuthorization(SubjectAuthorization.Policy)
            .RequireCors(BrowserPolicy).AllowAnonymous();
}
