using MacroMind.Application.Auth;

namespace MacroMind.Api.Middleware;

internal sealed class AuthDependencyExceptionMiddleware(RequestDelegate next)
{
    public async Task InvokeAsync(HttpContext context)
    {
        try
        {
            await next(context);
        }
        catch (AuthDependencyUnavailableException) when (!context.Response.HasStarted)
        {
            await Results.Problem(statusCode: StatusCodes.Status503ServiceUnavailable,
                title: "Authentication temporarily unavailable.").ExecuteAsync(context);
        }
    }
}
