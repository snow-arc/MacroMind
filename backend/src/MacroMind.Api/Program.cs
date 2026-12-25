using MacroMind.Infrastructure;
using MacroMind.Infrastructure.Health;
using Microsoft.AspNetCore.Http.HttpResults;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddProblemDetails();
builder.Services.AddInfrastructure(builder.Configuration);

if (builder.Environment.IsDevelopment())
{
    builder.Services.AddOpenApi();
}

var app = builder.Build();
app.UseExceptionHandler();

app.MapGet("/api/health", () => TypedResults.Ok(new { status = "Healthy" }));

app.MapGet("/api/health/ready",
    async Task<Results<Ok<ReadinessResponse>, JsonHttpResult<ReadinessResponse>>>
        (DependencyReadiness readiness, CancellationToken cancellationToken) =>
    {
        if (await readiness.IsReadyAsync(cancellationToken))
            return TypedResults.Ok(new ReadinessResponse("Healthy"));

        return TypedResults.Json(new ReadinessResponse("Unhealthy"),
            statusCode: StatusCodes.Status503ServiceUnavailable);
    })
    .Produces<ReadinessResponse>(StatusCodes.Status503ServiceUnavailable);

if (app.Environment.IsDevelopment())
{
    app.MapOpenApi("/openapi/{documentName}.json");
}

app.Run();

public partial class Program { }

internal sealed record ReadinessResponse(string Status);
