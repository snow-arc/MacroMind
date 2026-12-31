using MacroMind.Application.Auth;

namespace MacroMind.Infrastructure.Auth;

internal sealed class BcryptPasswordHasher : IPasswordHasher
{
    private const int Cost = 12;
    // Valid cost-12 bcrypt hash of a dummy value. Never represents a stored user's password.
    private const string DummyHash = "$2a$12$R9h/cIPz0gi.URNNX3kh2eDgfk92qtQXuqvHRuq19YKN8.2PstkI.";

    public string Hash(string password) => BCrypt.Net.BCrypt.HashPassword(password, workFactor: Cost);

    public bool Verify(string password, string? hash) =>
        BCrypt.Net.BCrypt.Verify(password, hash ?? DummyHash) && hash is not null;
}
