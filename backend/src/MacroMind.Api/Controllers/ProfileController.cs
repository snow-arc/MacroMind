using MacroMind.Api.Auth;
using MacroMind.Api.DTOs.Profiles;
using MacroMind.Api.Extensions;
using MacroMind.Api.Serialization.Profiles;
using MacroMind.Api.Validators.Profiles;
using MacroMind.Application.Profiles;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Cors;
using Microsoft.AspNetCore.Mvc;

namespace MacroMind.Api.Controllers;

// No automatic model binding or client-error mapping: the existing wire contract uses strict
// manual input and HTTP results with fixed JSON/empty responses independent of Accept.
[Route(ProfileHttpPolicy.Path)]
[Tags("Profiles")]
[Authorize(Policy = SubjectAuthorization.Policy)]
[EnableCors(ProfileHttpPolicy.BrowserPolicy)]
public sealed class ProfileController(IProfileService profiles) : ControllerBase
{
    [HttpGet]
    [ProducesResponseType<ProfileResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> GetAsync()
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (!ProfileRequestValidator.TryReadAsOf(Request.Query, out var asOf))
            return Results.BadRequest();

        return Respond(await profiles.GetAsync(subject, asOf, HttpContext.RequestAborted));
    }

    [HttpPut]
    [ProducesResponseType<ProfileResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> PutAsync()
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        if (Request.Query.Count != 0)
            return Results.BadRequest();
        if (!Request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);

        var cancellationToken = HttpContext.RequestAborted;
        var input = await ProfileRequestReader.ReadAsync(Request, cancellationToken);
        if (input is null || ProfileRequestValidator.ToCommand(input) is not { } command)
            return Results.BadRequest();

        return Respond(await profiles.PutAsync(subject, command, cancellationToken));
    }

    private static IResult Respond(ProfileResult result) => result switch
    {
        ProfileResult.Found profile => Results.Ok(new ProfileResponseDto(
            profile.TimeZone, profile.AgeYears, profile.HeightCm, profile.WeightKg, profile.BiologicalSex,
            profile.GoalPreference, profile.LeanMassKg, profile.RecordedAtUtc, profile.LocalDate,
            profile.EffectiveDate, ToTargetDto(profile.Target))),
        ProfileResult.NotFound => Results.NotFound(),
        ProfileResult.Invalid => Results.BadRequest(),
        ProfileResult.StorageUnavailable => Results.Problem(statusCode: StatusCodes.Status503ServiceUnavailable,
            title: "Profile storage temporarily unavailable."),
        _ => throw new InvalidOperationException("Unexpected profile result.")
    };

    private static ProfileTargetDto ToTargetDto(ProfileTarget target) => target switch
    {
        ProfileTarget.PolicyNotApproved => new ProfileTargetDto("unavailable", "policyNotApproved", null),
        _ => throw new InvalidOperationException("Unexpected profile target state.")
    };
}
