using System.Diagnostics.CodeAnalysis;

namespace MacroMind.Domain.Profiles;

public sealed class ProfileValues
{
    private readonly TimeZoneInfo zone;

    private ProfileValues(string timeZone, int ageYears, decimal heightCm, decimal weightKg,
        string? biologicalSex, string goalPreference, decimal? leanMassKg, TimeZoneInfo zone)
    {
        TimeZone = timeZone;
        AgeYears = ageYears;
        HeightCm = heightCm;
        WeightKg = weightKg;
        BiologicalSex = biologicalSex;
        GoalPreference = goalPreference;
        LeanMassKg = leanMassKg;
        this.zone = zone;
    }

    public string TimeZone { get; }
    public int AgeYears { get; }
    public decimal HeightCm { get; }
    public decimal WeightKg { get; }
    public string? BiologicalSex { get; }
    public string GoalPreference { get; }
    public decimal? LeanMassKg { get; }

    public static bool TryCreate(string? timeZone, int ageYears, decimal heightCm, decimal weightKg,
        string? biologicalSex, string? goalPreference, decimal? leanMassKg,
        [NotNullWhen(true)] out ProfileValues? values)
    {
        values = null;
        if (ageYears is < 1 or > 130 ||
            biologicalSex is not (null or "female" or "male") ||
            goalPreference is not ("lose" or "maintain" or "gain") ||
            !IsValidAmount(heightCm, 300m) || !IsValidAmount(weightKg, 1000m) ||
            (leanMassKg is { } lean && !IsValidAmount(lean, weightKg)) ||
            timeZone is null || !TryResolveZone(timeZone, out var zone))
            return false;

        values = new ProfileValues(timeZone, ageYears, heightCm, weightKg, biologicalSex, goalPreference,
            leanMassKg, zone);
        return true;
    }

    internal DateOnly GetLocalDate(DateTime utcNow) =>
        DateOnly.FromDateTime(TimeZoneInfo.ConvertTimeFromUtc(utcNow, zone));

    private static bool IsValidAmount(decimal value, decimal max) =>
        value > 0 && value <= max && decimal.Round(value, 2) == value;

    private static bool TryResolveZone(string id, out TimeZoneInfo zone)
    {
        zone = TimeZoneInfo.Utc;
        if (id == "UTC")
            return true;
        if (id.Length is < 1 or > 255 || id.StartsWith('/') || id.EndsWith('/') ||
            id.Contains("//", StringComparison.Ordinal) ||
            id.StartsWith("posix/", StringComparison.OrdinalIgnoreCase) ||
            id.StartsWith("right/", StringComparison.OrdinalIgnoreCase) ||
            id.Equals("localtime", StringComparison.OrdinalIgnoreCase) ||
            id.Equals("posixrules", StringComparison.OrdinalIgnoreCase) ||
            id.Any(c => !(char.IsAsciiLetterOrDigit(c) || c is '/' or '_' or '-' or '+')))
            return false;

        if (!TimeZoneInfo.TryFindSystemTimeZoneById(id, out var resolved) || !resolved.HasIanaId)
            return false;
        zone = resolved;
        return true;
    }
}
