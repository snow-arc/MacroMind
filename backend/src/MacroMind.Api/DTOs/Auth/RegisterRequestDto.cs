namespace MacroMind.Api.DTOs.Auth;

internal sealed record RegisterRequestDto(string? Name, string? Email, string? Password);
