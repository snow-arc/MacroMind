namespace MacroMind.Domain.Foods;

public static class Gtin
{
    public static string? Normalize(string? value)
    {
        if (value is null || value.Length is not (8 or 12 or 13 or 14))
            return null;

        var sum = 0;
        for (var i = value.Length - 1; i >= 0; i--)
        {
            var digit = value[i] - '0';
            if (digit is < 0 or > 9)
                return null;
            sum += digit * ((value.Length - 1 - i) % 2 == 0 ? 1 : 3);
        }

        return sum % 10 == 0 ? value.PadLeft(14, '0') : null;
    }
}
