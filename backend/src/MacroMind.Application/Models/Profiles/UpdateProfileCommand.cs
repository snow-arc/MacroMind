namespace MacroMind.Application.Profiles;

public sealed record UpdateProfileCommand(string? TimeZone, int AgeYears, decimal HeightCm, decimal WeightKg,
    string? BiologicalSex, string? GoalPreference, decimal? LeanMassKg);
