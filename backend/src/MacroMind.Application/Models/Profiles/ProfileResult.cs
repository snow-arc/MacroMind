namespace MacroMind.Application.Profiles;

public abstract record ProfileResult
{
    private ProfileResult() { }

    public sealed record Found(string TimeZone, int AgeYears, decimal HeightCm, decimal WeightKg,
        string? BiologicalSex, string GoalPreference, decimal? LeanMassKg, DateTime RecordedAtUtc,
        DateOnly LocalDate, DateOnly EffectiveDate, ProfileTarget Target) : ProfileResult;

    public sealed record NotFound : ProfileResult;
    public sealed record Invalid : ProfileResult;
    public sealed record StorageUnavailable : ProfileResult;
}

public enum ProfileTarget
{
    PolicyNotApproved
}
