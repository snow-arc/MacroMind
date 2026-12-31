namespace MacroMind.Application.Auth;

public interface IAuthSessionStore
{
    Task<bool> CreateAsync(AuthSubject subject, string credentialHash, CancellationToken cancellationToken);
    Task<bool> RotateAsync(AuthSubject subject, string currentHash, string nextHash, CancellationToken cancellationToken);
    Task<bool> IsActiveAsync(AuthSubject subject, CancellationToken cancellationToken);
    Task<bool> RevokeAsync(AuthSubject subject, CancellationToken cancellationToken);
}
