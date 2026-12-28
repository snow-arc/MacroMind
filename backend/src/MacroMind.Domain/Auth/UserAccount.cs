namespace MacroMind.Domain.Auth;

public sealed class UserAccount(Guid id, string name, string email, string normalizedEmail, string passwordHash)
{
    public Guid Id { get; private set; } = id;
    public string Name { get; private set; } = name;
    public string Email { get; private set; } = email;
    public string NormalizedEmail { get; private set; } = normalizedEmail;
    public string PasswordHash { get; private set; } = passwordHash;
}
