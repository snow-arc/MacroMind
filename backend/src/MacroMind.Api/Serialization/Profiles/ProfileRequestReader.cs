using System.Text.Json;
using System.Text.Json.Serialization;
using MacroMind.Api.DTOs.Profiles;

namespace MacroMind.Api.Serialization.Profiles;

internal static class ProfileRequestReader
{
    private const int MaxJsonBytes = 4096;
    private static readonly JsonSerializerOptions JsonOptions = new()
    {
        PropertyNamingPolicy = JsonNamingPolicy.CamelCase,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        AllowDuplicateProperties = false
    };

    public static async Task<UpdateProfileRequestDto?> ReadAsync(
        HttpRequest request, CancellationToken cancellationToken)
    {
        if (request.ContentLength > MaxJsonBytes)
            return null;

        var body = new byte[MaxJsonBytes + 1];
        try
        {
            var length = await request.Body.ReadAtLeastAsync(body, body.Length, false, cancellationToken);
            if (length > MaxJsonBytes)
                return null;
            return JsonSerializer.Deserialize<UpdateProfileRequestDto>(body.AsSpan(0, length), JsonOptions);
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
