namespace MacroMind.Api.DTOs.Auth;

internal sealed record AuthTokenResponseDto(string AccessToken, string RefreshToken);
