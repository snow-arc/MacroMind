using MacroMind.Api.DTOs.Health;
using MacroMind.Application.Interfaces.Health;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace MacroMind.Api.Controllers;

[AllowAnonymous]
[ApiExplorerSettings(IgnoreApi = false)]
[Route("api/health")]
public sealed class HealthController(IDependencyReadiness readiness) : ControllerBase
{
    [HttpGet]
    [ProducesResponseType<HealthResponse>(StatusCodes.Status200OK, "application/json")]
    public IResult Get() => Results.Ok(new HealthResponse("Healthy"));

    [HttpGet("ready")]
    [ProducesResponseType<HealthResponse>(StatusCodes.Status200OK, "application/json")]
    [ProducesResponseType<HealthResponse>(StatusCodes.Status503ServiceUnavailable, "application/json")]
    public async Task<IResult> GetReadinessAsync()
    {
        if (await readiness.IsReadyAsync(HttpContext.RequestAborted))
            return Results.Ok(new HealthResponse("Healthy"));

        return Results.Json(new HealthResponse("Unhealthy"),
            statusCode: StatusCodes.Status503ServiceUnavailable);
    }
}
