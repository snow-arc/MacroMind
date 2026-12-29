using System.Text.Json;

namespace MacroMind.Api.DTOs.Profiles;

internal sealed class UpdateProfileRequestDto
{
    public required string? TimeZone { get; init; }
    public required int AgeYears { get; init; }
    public required JsonElement HeightCm { get; init; }
    public required JsonElement WeightKg { get; init; }
    public required string? BiologicalSex { get; init; }
    public required string? GoalPreference { get; init; }
    public required JsonElement LeanMassKg { get; init; }
}
