using MacroMind.Application.Auth;
using MacroMind.Domain.Profiles;

namespace MacroMind.Application.Profiles;

public sealed class ProfileService(IProfileRevisions revisions) : IProfileService
{
    public async Task<ProfileResult> GetAsync(AuthSubject subject, DateOnly? asOf, CancellationToken cancellationToken)
    {
        try
        {
            return ToResult(await revisions.FindAsync(subject, asOf, cancellationToken));
        }
        catch (ProfileStoreUnavailableException)
        {
            return new ProfileResult.StorageUnavailable();
        }
    }

    public async Task<ProfileResult> PutAsync(AuthSubject subject, UpdateProfileCommand command,
        CancellationToken cancellationToken)
    {
        if (!ProfileValues.TryCreate(command.TimeZone, command.AgeYears, command.HeightCm, command.WeightKg,
                command.BiologicalSex, command.GoalPreference, command.LeanMassKg, out var values))
            return new ProfileResult.Invalid();

        try
        {
            return ToResult(await revisions.PutAsync(subject, values, cancellationToken));
        }
        catch (ProfileStoreUnavailableException)
        {
            return new ProfileResult.StorageUnavailable();
        }
    }

    private static ProfileResult ToResult(ProfileRevision? row) => row is null
        ? new ProfileResult.NotFound()
        : new ProfileResult.Found(row.TimeZone, row.AgeYears, row.HeightCm, row.WeightKg,
            row.BiologicalSex, row.GoalPreference, row.LeanMassKg, row.RecordedAtUtc,
            row.LocalDate, row.EffectiveDate, ProfileTarget.PolicyNotApproved);
}
