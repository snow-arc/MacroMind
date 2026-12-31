namespace MacroMind.Application.Auth;

public sealed record SessionGrant(AuthSubject Subject, string RefreshToken);
