using MacroMind.Infrastructure.Options;
using Microsoft.AspNetCore.Cors.Infrastructure;
using Microsoft.Extensions.Options;

namespace MacroMind.Api.Extensions;

internal static class AuthCorsPolicy
{
    internal const string BrowserPolicy = "ConfiguredBrowserOrigins";

    public static void AddAuthCors(this IServiceCollection services)
    {
        services.AddCors();
        services.AddOptions<CorsOptions>().Configure<IOptions<AuthOptions>>((cors, auth) =>
            cors.AddPolicy(BrowserPolicy, policy => policy
                .SetIsOriginAllowed(origin => auth.Value.AllowedOrigins.Contains(origin, StringComparer.Ordinal))
                .WithMethods(HttpMethods.Get, HttpMethods.Post)
                .WithHeaders("Authorization", "Content-Type")));
    }

    public static void UseAuthOriginGuard(this WebApplication app) =>
        app.Use(async (context, next) =>
        {
            if (context.Request.Path.StartsWithSegments(AuthSetup.Path) &&
                context.Request.Headers.TryGetValue("Origin", out var origins) &&
                (origins.Count != 1 || !context.RequestServices.GetRequiredService<IOptions<AuthOptions>>()
                    .Value.AllowedOrigins.Contains(origins[0], StringComparer.Ordinal)))
            {
                context.Response.StatusCode = StatusCodes.Status403Forbidden;
                return;
            }
            await next(context);
        });
}
