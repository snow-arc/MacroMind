namespace MacroMind.Application.Profiles;

// Synthetic arithmetic fixtures only. No eligibility/activity policy, DI registration, or runtime callers.
internal static class SyntheticEnergyFormula
{
    internal static decimal CalculateBmr(int ageYears, decimal heightCm, decimal weightKg, bool isFemale) =>
        10m * weightKg + 6.25m * heightCm - 5m * ageYears + (isFemale ? -161m : 5m);

    internal static decimal CalculateTdee(decimal bmr, decimal activityFactor) => bmr * activityFactor;

    internal static decimal CalculateTarget(decimal tdee, string goal) => tdee + (goal switch
    {
        "lose" => -500m,
        "maintain" => 0m,
        "gain" => 300m,
        _ => throw new ArgumentOutOfRangeException(nameof(goal))
    });

    internal static decimal RoundKcal(decimal value) => decimal.Round(value, 0, MidpointRounding.AwayFromZero);
}
