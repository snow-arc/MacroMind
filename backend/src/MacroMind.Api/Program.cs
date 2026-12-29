using MacroMind.Api.Auth;
using MacroMind.Api.Extensions;
using MacroMind.Application.Auth;
using MacroMind.Application.Profiles;
using MacroMind.Infrastructure;
using MacroMind.Infrastructure.Health;
using Microsoft.AspNetCore.Http.HttpResults;

var builder = WebApplication.CreateBuilder(args);
// The hosting start/finish messages include raw query strings, even for rejected profile requests.
builder.Logging.AddFilter("Microsoft.AspNetCore.Hosting.Diagnostics", LogLevel.Warning);
builder.Services.AddProblemDetails();
builder.Services.AddInfrastructure(builder.Configuration);
builder.Services.AddMacroMindAuth();
builder.Services.AddProfileCors();
builder.Services.AddControllers();
builder.Services.AddScoped<IProfileService, ProfileService>();

if (builder.Environment.IsDevelopment())
{
    builder.Services.AddOpenApi();
}

var app = builder.Build();
app.UseAuthResponseHeaders();
app.UseProfileResponseHeadersAndOriginGuard();
app.UseExceptionHandler();
app.UseMacroMindAuth();
app.Use(async (context, next) =>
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
});
app.MapMacroMindAuth();
app.MapControllers();
app.MapProfileOptions();

app.MapGet("/api/health", () => TypedResults.Ok(new { status = "Healthy" })).AllowAnonymous();

app.MapGet("/api/health/ready",
    async Task<Results<Ok<ReadinessResponse>, JsonHttpResult<ReadinessResponse>>>
        (DependencyReadiness readiness, CancellationToken cancellationToken) =>
    {
        if (await readiness.IsReadyAsync(cancellationToken))
            return TypedResults.Ok(new ReadinessResponse("Healthy"));

        return TypedResults.Json(new ReadinessResponse("Unhealthy"),
            statusCode: StatusCodes.Status503ServiceUnavailable);
    })
    .Produces<ReadinessResponse>(StatusCodes.Status503ServiceUnavailable).AllowAnonymous();

if (app.Environment.IsDevelopment())
{
    app.MapOpenApi("/openapi/{documentName}.json").AllowAnonymous();
}

app.Run();

public partial class Program { }

internal sealed record ReadinessResponse(string Status);
