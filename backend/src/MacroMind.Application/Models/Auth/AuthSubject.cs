namespace MacroMind.Application.Auth;

public readonly record struct AuthSubject(Guid UserId, Guid SessionId)
{
    public bool Owns(Guid ownerId) => UserId != Guid.Empty && UserId == ownerId;
}
