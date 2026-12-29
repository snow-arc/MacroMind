using System.Reflection;
using MacroMind.Application.Auth;
using Xunit;

namespace MacroMind.IntegrationTests;

public sealed class ProfileFormulaTests
{
    private static readonly Type Formula = typeof(AuthSubject).Assembly.GetType(
        "MacroMind.Application.Profiles.SyntheticEnergyFormula", throwOnError: false)
        ?? throw new Xunit.Sdk.XunitException(
            "Missing agreed helper MacroMind.Application.Profiles.SyntheticEnergyFormula.");

    [Fact]
    public void P01_bmr_uses_exact_decimal_arithmetic_for_female_and_male()
    {
        Assert.Equal(1805m, Invoke<decimal>("CalculateBmr", 25, 180m, 80m, false));
        Assert.Equal(1345.25m, Invoke<decimal>("CalculateBmr", 25, 165m, 60m, true));
        Assert.Equal(1429.5625m, Invoke<decimal>("CalculateBmr", 34, 172.25m, 68.40m, true));
        Assert.Equal(1595.5625m, Invoke<decimal>("CalculateBmr", 34, 172.25m, 68.40m, false));
    }

    [Fact]
    public void P02_tdee_and_goal_targets_keep_exact_arithmetic_until_final_rounding()
    {
        const decimal bmr = 1429.5625m;
        var tdee = Invoke<decimal>("CalculateTdee", bmr, 1.375m);
        Assert.Equal(1965.6484375m, tdee);
        Assert.Equal(1465.6484375m, Invoke<decimal>("CalculateTarget", tdee, "lose"));
        Assert.Equal(tdee, Invoke<decimal>("CalculateTarget", tdee, "maintain"));
        Assert.Equal(2265.6484375m, Invoke<decimal>("CalculateTarget", tdee, "gain"));

        var maleTdee = Invoke<decimal>("CalculateTdee", 1805m, 1.2m);
        Assert.Equal(2166m, maleTdee);
        Assert.Equal(1666m, Invoke<decimal>("CalculateTarget", maleTdee, "lose"));
        Assert.Equal(2166m, Invoke<decimal>("CalculateTarget", maleTdee, "maintain"));
        Assert.Equal(2466m, Invoke<decimal>("CalculateTarget", maleTdee, "gain"));
        Assert.Equal(1614.3m, Invoke<decimal>("CalculateTdee", 1345.25m, 1.2m));
    }

    [Theory]
    [InlineData("1.5", 2)]
    [InlineData("2.5", 3)]
    [InlineData("-1.5", -2)]
    [InlineData("-2.5", -3)]
    public void Rounding_is_whole_kcal_away_from_zero(string value, decimal expected)
    {
        Assert.Equal(expected, Invoke<decimal>("RoundKcal", decimal.Parse(value,
            System.Globalization.CultureInfo.InvariantCulture)));
    }

    private static T Invoke<T>(string methodName, params object[] arguments)
    {
        var method = Formula.GetMethod(methodName, BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static);
        Assert.NotNull(method);
        return (T)method!.Invoke(null, arguments)!;
    }
}
