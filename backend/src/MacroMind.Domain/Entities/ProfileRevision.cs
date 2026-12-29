namespace MacroMind.Domain.Profiles;

public sealed class ProfileRevision
{
    // EF materializes the stored snapshot without recomputing its dates or validating it against today's zone data.
    private ProfileRevision(
        Guid ownerId, long revision, string timeZone, int ageYears, decimal heightCm, decimal weightKg,
        string? biologicalSex, string goalPreference, decimal? leanMassKg,
        DateTime recordedAtUtc, DateOnly localDate, DateOnly effectiveDate)
    {
        OwnerId = ownerId;
        Revision = revision;
        TimeZone = timeZone;
        AgeYears = ageYears;
        HeightCm = heightCm;
        WeightKg = weightKg;
        BiologicalSex = biologicalSex;
        GoalPreference = goalPreference;
        LeanMassKg = leanMassKg;
        RecordedAtUtc = recordedAtUtc;
        LocalDate = localDate;
        EffectiveDate = effectiveDate;
    }

    public Guid OwnerId { get; private set; }
    public long Revision { get; private set; }
    public string TimeZone { get; private set; }
    public int AgeYears { get; private set; }
    public decimal HeightCm { get; private set; }
    public decimal WeightKg { get; private set; }
    public string? BiologicalSex { get; private set; }
    public string GoalPreference { get; private set; }
    public decimal? LeanMassKg { get; private set; }
    public DateTime RecordedAtUtc { get; private set; }
    public DateOnly LocalDate { get; private set; }
    public DateOnly EffectiveDate { get; private set; }

    public bool HasSameValues(ProfileValues values) =>
        TimeZone == values.TimeZone && AgeYears == values.AgeYears && HeightCm == values.HeightCm &&
        WeightKg == values.WeightKg && BiologicalSex == values.BiologicalSex &&
        GoalPreference == values.GoalPreference && LeanMassKg == values.LeanMassKg;

    public static ProfileRevision Next(Guid ownerId, ProfileRevision? prior, ProfileValues values, DateTime utcNow)
    {
        ArgumentNullException.ThrowIfNull(values);
        if (ownerId == Guid.Empty || (prior is not null && prior.OwnerId != ownerId))
            throw new ArgumentException("A revision must belong to the same valid owner.", nameof(ownerId));
        if (utcNow.Kind != DateTimeKind.Utc)
            throw new ArgumentException("The revision timestamp must be UTC.", nameof(utcNow));

        var localDate = values.GetLocalDate(utcNow);
        var effectiveDate = prior is not null && prior.EffectiveDate > localDate ? prior.EffectiveDate : localDate;
        var revision = checked((prior?.Revision ?? 0) + 1);
        return new ProfileRevision(ownerId, revision, values.TimeZone, values.AgeYears,
            values.HeightCm, values.WeightKg, values.BiologicalSex, values.GoalPreference, values.LeanMassKg,
            utcNow, localDate, effectiveDate);
    }
}
