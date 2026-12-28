using System.Text.Json;
using MacroMind.Application.Auth;

namespace MacroMind.Api.Auth;

internal static class AuthEndpoints
{
    private const int MaxJsonBytes = 4096;
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web);

    public static void MapMacroMindAuth(this WebApplication app)
    {
        var auth = app.MapGroup("/api/auth").WithTags("Auth");
        auth.MapPost("/register", RegisterAsync).AllowAnonymous().RequireRateLimiting("auth-register")
            .Accepts<RegisterRequest>("application/json").Produces<UserIdentity>(StatusCodes.Status201Created);
        auth.MapPost("/login", LoginAsync).AllowAnonymous().RequireRateLimiting("auth-login")
            .Accepts<LoginRequest>("application/json").Produces<TokenResponse>();
        // Document JSON without Accepts metadata: routing's content-type matcher would preempt our 401.
        auth.MapPost("/refresh", RefreshAsync).AllowAnonymous().RequireRateLimiting("auth-refresh")
            .WithDescription("Send JSON {\"refreshToken\":\"...\"}. Missing or invalid credentials return 401.")
            .Produces<TokenResponse>();
        auth.MapPost("/logout", LogoutAsync).RequireAuthorization(SubjectAuthorization.Policy)
            .Produces(StatusCodes.Status204NoContent);
        auth.MapGet("/me", MeAsync).RequireAuthorization(SubjectAuthorization.Policy).Produces<UserIdentity>();
    }

    private static async Task<IResult> RegisterAsync(HttpRequest request, AccountService accounts,
        CancellationToken cancellationToken)
    {
        if (!request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);
        var input = await ReadJsonAsync<RegisterRequest>(request, cancellationToken);
        if (input is null)
            return Results.BadRequest();
        var (valid, identity) = await accounts.RegisterAsync(input.Name, input.Email, input.Password, cancellationToken);
        if (!valid)
            return Results.BadRequest();
        return identity is null ? Results.Conflict() : Results.Json(identity, statusCode: StatusCodes.Status201Created);
    }

    private static async Task<IResult> LoginAsync(HttpRequest request, AccountService accounts, SessionService sessions,
        AccessTokens tokens, CancellationToken cancellationToken)
    {
        if (!request.HasJsonContentType())
            return Results.StatusCode(StatusCodes.Status415UnsupportedMediaType);
        var input = await ReadJsonAsync<LoginRequest>(request, cancellationToken);
        if (input is null)
            return Results.BadRequest();
        var user = await accounts.AuthenticateAsync(input.Email, input.Password, cancellationToken);
        return user is null
            ? Results.Unauthorized()
            : Issue(tokens, await sessions.StartAsync(user.Value, cancellationToken));
    }

    private static async Task<IResult> RefreshAsync(HttpRequest request, SessionService sessions,
        AccessTokens tokens, CancellationToken cancellationToken)
    {
        var input = await ReadJsonAsync<RefreshRequest>(request, cancellationToken);
        var renewed = input is null ? null : await sessions.RefreshAsync(input.RefreshToken, cancellationToken);
        return renewed is null ? Results.Unauthorized() : Issue(tokens, renewed);
    }

    private static async Task<IResult> LogoutAsync(HttpContext context, SessionService sessions,
        CancellationToken cancellationToken)
    {
        if (!context.User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        return await sessions.RevokeAsync(subject, cancellationToken)
            ? Results.NoContent()
            : Results.Unauthorized();
    }

    private static async Task<IResult> MeAsync(HttpContext context, AccountService accounts,
        CancellationToken cancellationToken)
    {
        if (!context.User.TryGetSubject(out var subject))
            return Results.Unauthorized();
        var identity = await accounts.FindIdentityAsync(subject, cancellationToken);
        return identity is null ? Results.Unauthorized() : Results.Ok(identity);
    }

    private static async Task<T?> ReadJsonAsync<T>(HttpRequest request, CancellationToken cancellationToken)
        where T : class
    {
        if (!request.HasJsonContentType() || request.ContentLength > MaxJsonBytes)
            return null;
        var buffer = new byte[MaxJsonBytes + 1];
        try
        {
            var length = await request.Body.ReadAtLeastAsync(buffer, buffer.Length, false, cancellationToken);
            return length > MaxJsonBytes ? null : JsonSerializer.Deserialize<T>(buffer.AsSpan(0, length), JsonOptions);
        }
        catch (JsonException)
        {
            return null;
        }
        catch (BadHttpRequestException)
        {
            return null;
        }
    }

    private static IResult Issue(AccessTokens tokens, SessionGrant grant) =>
        Results.Ok(new TokenResponse(tokens.Mint(grant.Subject), grant.RefreshToken));

    internal sealed record RegisterRequest(string? Name, string? Email, string? Password);
    internal sealed record LoginRequest(string? Email, string? Password);
    internal sealed record RefreshRequest(string? RefreshToken);
    internal sealed record TokenResponse(string AccessToken, string RefreshToken);
}
