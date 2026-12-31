namespace MacroMind.Application.Auth;

public interface IAuthService
{
    Task<RegistrationResult> RegisterAsync(string? name, string? email, string? password,
        CancellationToken cancellationToken);
    Task<AuthTokens?> LoginAsync(string? email, string? password, CancellationToken cancellationToken);
    Task<AuthTokens?> RefreshAsync(string? refreshToken, CancellationToken cancellationToken);
    Task<bool> LogoutAsync(AuthSubject subject, CancellationToken cancellationToken);
    Task<UserIdentity?> GetIdentityAsync(AuthSubject subject, CancellationToken cancellationToken);
}
