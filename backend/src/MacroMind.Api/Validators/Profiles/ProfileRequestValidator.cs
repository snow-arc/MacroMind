using System.Globalization;
using System.Text.Json;
using MacroMind.Api.DTOs.Profiles;
using MacroMind.Application.Profiles;

namespace MacroMind.Api.Validators.Profiles;

internal static class ProfileRequestValidator
{
    public static bool TryReadAsOf(IQueryCollection query, out DateOnly? asOf)
    {
        asOf = null;
        if (query.Count == 0)
            return true;
        if (query.Count != 1)
            return false;

        var parameter = query.Single();
        if (parameter.Key != "asOf" || parameter.Value.Count != 1 ||
            parameter.Value[0] is not { Length: 10 } value ||
            !DateOnly.TryParseExact(value, "yyyy-MM-dd", CultureInfo.InvariantCulture, DateTimeStyles.None, out var date))
            return false;

        asOf = date;
        return true;
    }

    public static UpdateProfileCommand? ToCommand(UpdateProfileRequestDto input)
    {
        if (!TryReadAmount(input.HeightCm, out var height) || !TryReadAmount(input.WeightKg, out var weight))
            return null;

        decimal? leanMass = null;
        if (input.LeanMassKg.ValueKind != JsonValueKind.Null)
        {
            if (!TryReadAmount(input.LeanMassKg, out var lean))
                return null;
            leanMass = lean;
        }

        return new UpdateProfileCommand(input.TimeZone, input.AgeYears, height, weight,
            input.BiologicalSex, input.GoalPreference, leanMass);
    }

    private static bool TryReadAmount(JsonElement number, out decimal amount)
    {
        amount = default;
        if (number.ValueKind != JsonValueKind.Number)
            return false;
        // Check the literal before conversion: decimal parsing can round excess significant digits.
        var text = number.GetRawText().AsSpan();
        var point = text.IndexOf('.');
        return text.IndexOfAny('e', 'E') < 0 && (point < 0 || text.Length - point - 1 <= 2) &&
            number.TryGetDecimal(out amount);
    }
}
