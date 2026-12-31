namespace MacroMind.Application.Auth;

public sealed class AuthDependencyUnavailableException : Exception
{
    public AuthDependencyUnavailableException() : base("An authentication dependency is unavailable.") { }
}
