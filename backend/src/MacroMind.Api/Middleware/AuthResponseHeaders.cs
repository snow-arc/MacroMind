using MacroMind.Api.Extensions;

namespace MacroMind.Api.Middleware;

internal static class AuthResponseHeaders
{
    public static void UseAuthResponseHeaders(this WebApplication app) =>
        app.Use((context, next) =>
        {
            if (context.Request.Path.StartsWithSegments(AuthSetup.Path))
            {
                context.Response.OnStarting(() =>
                {
                    context.Response.Headers.CacheControl = "no-store";
                    return Task.CompletedTask;
                });
            }
            return next(context);
        });
}
