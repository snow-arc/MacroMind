using System.Text.Json;

namespace MacroMind.Api.Serialization.Auth;

internal static class AuthRequestReader
{
    private const int MaxJsonBytes = 4096;
    private static readonly JsonSerializerOptions JsonOptions = new(JsonSerializerDefaults.Web);

    public static async Task<T?> ReadAsync<T>(HttpRequest request, CancellationToken cancellationToken)
        where T : class
    {
        if (!request.HasJsonContentType() || request.ContentLength > MaxJsonBytes)
            return null;
        var buffer = new byte[MaxJsonBytes + 1];
        try
        {
            var length = await request.Body.ReadAtLeastAsync(buffer, buffer.Length, false, cancellationToken);
            return length > MaxJsonBytes ? null : JsonSerializer.Deserialize<T>(buffer.AsSpan(0, length), JsonOptions);
        }
        catch (JsonException)
        {
            return null;
        }
        catch (BadHttpRequestException)
        {
            return null;
        }
    }
}
