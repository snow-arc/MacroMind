using MacroMind.Application.Auth;
using MacroMind.Domain.Profiles;

namespace MacroMind.Application.Profiles;

public interface IProfileRevisions
{
    Task<ProfileRevision?> FindAsync(AuthSubject subject, DateOnly? asOf, CancellationToken cancellationToken);
    Task<ProfileRevision?> PutAsync(AuthSubject subject, ProfileValues values,
        CancellationToken cancellationToken);
}

public sealed class ProfileStoreUnavailableException() : Exception("Profile storage temporarily unavailable.");
