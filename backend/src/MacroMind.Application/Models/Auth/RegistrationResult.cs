namespace MacroMind.Application.Auth;

public abstract record RegistrationResult
{
    private RegistrationResult() { }

    public sealed record Created(UserIdentity Identity) : RegistrationResult;
    public sealed record Invalid : RegistrationResult;
    public sealed record Duplicate : RegistrationResult;
}
