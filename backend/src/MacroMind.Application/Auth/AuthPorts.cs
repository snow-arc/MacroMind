using MacroMind.Domain.Auth;

namespace MacroMind.Application.Auth;

public interface IUserAccounts
{
    Task<bool> TryAddAsync(UserAccount user, CancellationToken cancellationToken);
    Task<UserAccount?> FindByEmailAsync(string normalizedEmail, CancellationToken cancellationToken);
    Task<UserIdentity?> FindIdentityAsync(Guid id, CancellationToken cancellationToken);
}

public interface IPasswordHasher
{
    string Hash(string password);
    bool Verify(string password, string? hash);
}

public interface IAuthSessionStore
{
    Task<bool> CreateAsync(AuthSubject subject, string credentialHash, CancellationToken cancellationToken);
    Task<bool> RotateAsync(AuthSubject subject, string currentHash, string nextHash, CancellationToken cancellationToken);
    Task<bool> IsActiveAsync(AuthSubject subject, CancellationToken cancellationToken);
    Task<bool> RevokeAsync(AuthSubject subject, CancellationToken cancellationToken);
}

public sealed class AuthDependencyUnavailableException : Exception
{
    public AuthDependencyUnavailableException() : base("An authentication dependency is unavailable.") { }
}

public readonly record struct AuthSubject(Guid UserId, Guid SessionId)
{
    public bool Owns(Guid ownerId) => UserId != Guid.Empty && UserId == ownerId;
}

public sealed record UserIdentity(Guid Id, string Name, string Email);
