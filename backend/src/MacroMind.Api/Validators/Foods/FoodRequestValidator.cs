using System.Globalization;
using System.Text;
using System.Text.Json;
using MacroMind.Api.DTOs.Foods;
using MacroMind.Domain.Foods;

namespace MacroMind.Api.Validators.Foods;

internal static class FoodRequestValidator
{
    public static bool TryReadSearch(HttpRequest request, out string? query, out int page, out int pageSize)
    {
        query = null;
        page = 1;
        pageSize = 20;
        // Bound the encoded query too, before ASP.NET parses its parameters.
        if (request.QueryString.Value?.Length > 4096)
            return false;
        foreach (var parameter in request.Query)
        {
            if (parameter.Value.Count != 1 || parameter.Value[0] is not { } value)
                return false;
            switch (parameter.Key)
            {
                case "q":
                    if (value.Length > 120 || value.Contains('\0') || !HasSearchableText(value))
                        return false;
                    query = value.Trim();
                    break;
                case "page":
                    if (!TryPositiveInteger(value, 1000, out page))
                        return false;
                    break;
                case "pageSize":
                    if (!TryPositiveInteger(value, 50, out pageSize))
                        return false;
                    break;
                default:
                    return false;
            }
        }
        return true;
    }

    public static FoodValues? ToValues(FoodWriteDto input)
    {
        var name = input.Name?.Trim();
        var brand = input.Brand?.Trim();
        var gtin = Gtin.Normalize(input.Gtin);
        var nutrients = input.Per100g;
        if (name is not { Length: >= 1 and <= 160 } || name.Contains('\0') ||
            brand is not null && (brand.Length is < 1 or > 120 || brand.Contains('\0')) ||
            input.Gtin is not null && gtin is null ||
            nutrients is null || nutrients.CarbohydrateBasis is not ("total" or "available") ||
            !TryAmount(nutrients.EnergyKcal, 1000, out var energy) ||
            !TryAmount(nutrients.ProteinG, 100, out var protein) ||
            !TryAmount(nutrients.CarbohydrateG, 100, out var carbohydrate) ||
            !TryAmount(nutrients.FatG, 100, out var fat) ||
            !TryOptionalAmount(nutrients.FiberG, 100, out var fiber) ||
            !TryOptionalAmount(nutrients.SugarsG, 100, out var sugars) ||
            !TryOptionalAmount(nutrients.SodiumMg, 100000, out var sodium))
            return null;

        return new FoodValues(name, brand, gtin, new NutrientsPer100g(energy, protein, carbohydrate,
            fat, nutrients.CarbohydrateBasis, fiber, sugars, sodium));
    }

    private static bool HasSearchableText(string value)
    {
        foreach (var rune in value.EnumerateRunes())
            if (Rune.IsLetterOrDigit(rune))
                return true;
        return false;
    }

    private static bool TryPositiveInteger(string text, int max, out int number) =>
        int.TryParse(text, NumberStyles.None, CultureInfo.InvariantCulture, out number) &&
        // Int32.TryParse tolerates trailing NUL characters even with NumberStyles.None.
        !text.Contains('\0') && number >= 1 && number <= max;

    private static bool TryAmount(JsonElement number, decimal max, out decimal amount)
    {
        amount = default;
        if (number.ValueKind != JsonValueKind.Number)
            return false;
        var literal = number.GetRawText().AsSpan();
        var point = literal.IndexOf('.');
        return literal.IndexOfAny('e', 'E') < 0 && (point < 0 || literal.Length - point - 1 <= 3) &&
            number.TryGetDecimal(out amount) && amount >= 0 && amount <= max;
    }

    private static bool TryOptionalAmount(JsonElement number, decimal max, out decimal? amount)
    {
        amount = null;
        if (number.ValueKind is JsonValueKind.Undefined or JsonValueKind.Null)
            return true;
        if (!TryAmount(number, max, out var value))
            return false;
        amount = value;
        return true;
    }
}
