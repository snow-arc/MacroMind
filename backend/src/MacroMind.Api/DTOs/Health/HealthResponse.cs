using System.Text.Json.Serialization;

namespace MacroMind.Api.DTOs.Health;

internal sealed record HealthResponse([property: JsonPropertyName("status")] string Status);
