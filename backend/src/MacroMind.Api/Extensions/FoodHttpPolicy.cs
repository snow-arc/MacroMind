using MacroMind.Api.Auth;
using MacroMind.Infrastructure.Options;
using Microsoft.AspNetCore.Cors.Infrastructure;
using Microsoft.Extensions.Options;

namespace MacroMind.Api.Extensions;

internal static class FoodHttpPolicy
{
    internal const string Path = "/api/foods";
    internal const string BrowserPolicy = "FoodBrowserOrigins";

    public static void AddFoodCors(this IServiceCollection services) =>
        services.AddOptions<CorsOptions>().Configure<IOptions<AuthOptions>>((cors, auth) =>
            cors.AddPolicy(BrowserPolicy, policy => policy
                .SetIsOriginAllowed(origin => auth.Value.AllowedOrigins.Contains(origin, StringComparer.Ordinal))
                .WithMethods(HttpMethods.Get, HttpMethods.Post, HttpMethods.Put, HttpMethods.Delete)
                .WithHeaders("Authorization", "Content-Type")));

    public static void UseFoodResponseHeadersAndOriginGuard(this WebApplication app) =>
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

    public static void MapFoodOptions(this WebApplication app)
    {
        foreach (var path in new[] { Path, Path + "/{id:guid}", Path + "/barcode/{gtin}",
                     Path + "/custom", Path + "/custom/{id:guid}" })
        {
            // CORS middleware handles browser preflight before authorization. Plain OPTIONS
            // is not a preflight and does not get an anonymous endpoint.
            app.MapMethods(path, [HttpMethods.Options], () => Results.NoContent())
                .RequireCors(BrowserPolicy).RequireAuthorization(SubjectAuthorization.Policy).ExcludeFromDescription();
        }
    }
}
