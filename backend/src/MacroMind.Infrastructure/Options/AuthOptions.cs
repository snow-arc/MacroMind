namespace MacroMind.Infrastructure.Options;

public sealed class AuthOptions
{
    public string? SigningKeyBase64 { get; set; }
    public string? Issuer { get; set; }
    public string? Audience { get; set; }
    public string[] AllowedOrigins { get; set; } = [];

    public byte[] DecodeKey() => Convert.FromBase64String(SigningKeyBase64!);

    public static bool HasSafeKey(AuthOptions options)
    {
        if (options.SigningKeyBase64 is not { Length: >= 44 and <= 344 } encoded)
            return false;

        Span<byte> key = stackalloc byte[256];
        if (!Convert.TryFromBase64String(encoded, key, out var length) || length < 32 ||
            Convert.ToBase64String(key[..length]) != encoded)
            return false;

        // Reject obvious placeholders/repetitions. Operators must still generate a random key.
        Span<bool> seen = stackalloc bool[256];
        seen.Clear();
        var distinct = 0;
        foreach (var value in key[..length])
        {
            if (seen[value])
                continue;
            seen[value] = true;
            distinct++;
        }
        return distinct >= 16;
    }

    public static bool IsIdentifier(string? value) =>
        value is { Length: > 0 and <= 256 } && !value.Any(c => char.IsWhiteSpace(c) || char.IsControl(c));

    public static bool IsExactOrigin(string origin) =>
        !origin.Contains('*') && Uri.TryCreate(origin, UriKind.Absolute, out var uri) &&
        (uri.Scheme is "http" or "https") && uri.UserInfo.Length == 0 && !string.IsNullOrEmpty(uri.Host) &&
        origin == uri.GetLeftPart(UriPartial.Authority);
}
