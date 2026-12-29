namespace MacroMind.Api.DTOs.Profiles;

internal sealed record ProfileResponseDto(string TimeZone, int AgeYears, decimal HeightCm, decimal WeightKg,
    string? BiologicalSex, string GoalPreference, decimal? LeanMassKg, DateTime RecordedAtUtc,
    DateOnly LocalDate, DateOnly EffectiveDate, ProfileTargetDto Target);

internal sealed record ProfileTargetDto(string Status, string Reason, decimal? Kcal);
