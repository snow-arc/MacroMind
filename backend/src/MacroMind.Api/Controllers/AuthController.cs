using MacroMind.Api.Auth;
using MacroMind.Api.DTOs.Auth;
using MacroMind.Api.Extensions;
using MacroMind.Api.Policies;
using MacroMind.Api.Serialization.Auth;
using MacroMind.Application.Auth;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.RateLimiting;

namespace MacroMind.Api.Controllers;

// Manual input and HTTP results preserve the existing empty errors and ignore Accept negotiation.
[ApiExplorerSettings(IgnoreApi = false)]
[Route(AuthSetup.Path)]
[Tags("Auth")]
public sealed class AuthController(IAuthService auth) : ControllerBase
{
    [HttpPost("register")]
    [AllowAnonymous]
    [EnableRateLimiting(AuthRateLimiting.Register)]
    [AuthJsonRequest(typeof(RegisterRequestDto))]
    [ProducesResponseType<UserIdentityResponseDto>(StatusCodes.Status201Created, "application/json")]
    public async Task<IResult> RegisterAsync()
    {
        if (!Request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);

        var cancellationToken = HttpContext.RequestAborted;
        var input = await AuthRequestReader.ReadAsync<RegisterRequestDto>(Request, cancellationToken);
        if (input is null)
            return Results.BadRequest();

        var result = await auth.RegisterAsync(input.Name, input.Email, input.Password, cancellationToken);
        return result switch
        {
            RegistrationResult.Created created =>
                Results.Json(ToDto(created.Identity), statusCode: StatusCodes.Status201Created),
            RegistrationResult.Invalid => Results.BadRequest(),
            RegistrationResult.Duplicate => Results.Conflict(),
            _ => throw new InvalidOperationException("Unexpected registration result.")
        };
    }

    [HttpPost("login")]
    [AllowAnonymous]
    [EnableRateLimiting(AuthRateLimiting.Login)]
    [AuthJsonRequest(typeof(LoginRequestDto))]
    [ProducesResponseType<AuthTokenResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> LoginAsync()
    {
        if (!Request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);

        var cancellationToken = HttpContext.RequestAborted;
        var input = await AuthRequestReader.ReadAsync<LoginRequestDto>(Request, cancellationToken);
        return input is null
            ? Results.BadRequest()
            : Respond(await auth.LoginAsync(input.Email, input.Password, cancellationToken));
    }

    [HttpPost("refresh")]
    [AllowAnonymous]
    [EnableRateLimiting(AuthRateLimiting.Refresh)]
    // No Accepts metadata: routing would preempt the empty 401 for incompatible content types.
    [EndpointDescription("Send JSON {\"refreshToken\":\"...\"}. Missing or invalid credentials return 401.")]
    [ProducesResponseType<AuthTokenResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> RefreshAsync()
    {
        var cancellationToken = HttpContext.RequestAborted;
        var input = await AuthRequestReader.ReadAsync<RefreshRequestDto>(Request, cancellationToken);
        return input is null
            ? Results.Unauthorized()
            : Respond(await auth.RefreshAsync(input.RefreshToken, cancellationToken));
    }

    [HttpPost("logout")]
    [Authorize(Policy = SubjectAuthorization.Policy)]
    [ProducesResponseType(StatusCodes.Status204NoContent)]
    public async Task<IResult> LogoutAsync()
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();

        return await auth.LogoutAsync(subject, HttpContext.RequestAborted)
            ? Results.NoContent()
            : Results.Unauthorized();
    }

    [HttpGet("me")]
    [Authorize(Policy = SubjectAuthorization.Policy)]
    [ProducesResponseType<UserIdentityResponseDto>(StatusCodes.Status200OK, "application/json")]
    public async Task<IResult> MeAsync()
    {
        if (!User.TryGetSubject(out var subject))
            return Results.Unauthorized();

        var identity = await auth.GetIdentityAsync(subject, HttpContext.RequestAborted);
        return identity is null ? Results.Unauthorized() : Results.Ok(ToDto(identity));
    }

    private static UserIdentityResponseDto ToDto(UserIdentity identity) =>
        new(identity.Id, identity.Name, identity.Email);

    private static IResult Respond(AuthTokens? tokens) =>
        tokens is null ? Results.Unauthorized() : Results.Ok(new AuthTokenResponseDto(tokens.AccessToken, tokens.RefreshToken));
}
