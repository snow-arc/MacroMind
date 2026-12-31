namespace MacroMind.Application.Auth;

internal sealed class AuthService(AccountService accounts, SessionService sessions, IAccessTokenIssuer tokens)
    : IAuthService
{
    public async Task<RegistrationResult> RegisterAsync(string? name, string? email, string? password,
        CancellationToken cancellationToken)
    {
        var (valid, identity) = await accounts.RegisterAsync(name, email, password, cancellationToken);
        if (!valid)
            return new RegistrationResult.Invalid();

        return identity is null ? new RegistrationResult.Duplicate() : new RegistrationResult.Created(identity);
    }

    public async Task<AuthTokens?> LoginAsync(string? email, string? password, CancellationToken cancellationToken)
    {
        var user = await accounts.AuthenticateAsync(email, password, cancellationToken);
        return user is null ? null : Issue(await sessions.StartAsync(user.Value, cancellationToken));
    }

    public async Task<AuthTokens?> RefreshAsync(string? refreshToken, CancellationToken cancellationToken)
    {
        var renewed = await sessions.RefreshAsync(refreshToken, cancellationToken);
        return renewed is null ? null : Issue(renewed);
    }

    public Task<bool> LogoutAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        sessions.RevokeAsync(subject, cancellationToken);

    public Task<UserIdentity?> GetIdentityAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        accounts.FindIdentityAsync(subject, cancellationToken);

    private AuthTokens Issue(SessionGrant grant) => new(tokens.Mint(grant.Subject), grant.RefreshToken);
}
