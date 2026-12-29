using MacroMind.Application.Auth;

namespace MacroMind.Application.Profiles;

public interface IProfileService
{
    Task<ProfileResult> GetAsync(AuthSubject subject, DateOnly? asOf, CancellationToken cancellationToken);
    Task<ProfileResult> PutAsync(AuthSubject subject, UpdateProfileCommand command, CancellationToken cancellationToken);
}
