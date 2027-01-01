using System.Text.Json;
using System.Text.Json.Serialization;
using MacroMind.Api.DTOs.Foods;

namespace MacroMind.Api.Serialization.Foods;

internal static class FoodRequestReader
{
    private const int MaxJsonBytes = 4096;
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        AllowDuplicateProperties = false,
        MaxDepth = 4
    };

    public static async Task<FoodWriteDto?> ReadAsync(HttpRequest request, CancellationToken cancellationToken)
    {
        if (request.ContentLength > MaxJsonBytes)
            return null;

        var body = new byte[MaxJsonBytes + 1];
        try
        {
            var length = await request.Body.ReadAtLeastAsync(body, body.Length, false, cancellationToken);
            return length <= MaxJsonBytes
                ? JsonSerializer.Deserialize<FoodWriteDto>(body.AsSpan(0, length), JsonOptions)
                : null;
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
