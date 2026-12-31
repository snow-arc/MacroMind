using MacroMind.Domain.Auth;

namespace MacroMind.Application.Auth;

public interface IUserAccounts
{
    Task<bool> TryAddAsync(UserAccount user, CancellationToken cancellationToken);
    Task<UserAccount?> FindByEmailAsync(string normalizedEmail, CancellationToken cancellationToken);
    Task<UserIdentity?> FindIdentityAsync(Guid id, CancellationToken cancellationToken);
}
