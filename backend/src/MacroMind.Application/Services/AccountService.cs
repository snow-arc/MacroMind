using System.Net.Mail;
using System.Text;
using MacroMind.Domain.Auth;

namespace MacroMind.Application.Auth;

public sealed class AccountService(IUserAccounts users, IPasswordHasher passwords)
{
    public const int MaxNameLength = 100;
    public const int MaxEmailLength = 254;

    public async Task<(bool Valid, UserIdentity? Identity)> RegisterAsync(
        string? name, string? email, string? password, CancellationToken cancellationToken)
    {
        if (name is null || name.Length > MaxNameLength || name.Any(char.IsControl) ||
            !TryEmail(email, out var trimmedEmail) || !IsPasswordBounded(password) || password!.Length < 8)
            return (false, null);

        name = name.Trim();
        if (name.Length == 0)
            return (false, null);

        cancellationToken.ThrowIfCancellationRequested();
        var user = new UserAccount(Guid.NewGuid(), name, trimmedEmail, trimmedEmail.ToUpperInvariant(),
            passwords.Hash(password));
        return await users.TryAddAsync(user, cancellationToken)
            ? (true, new UserIdentity(user.Id, user.Name, user.Email))
            : (true, null);
    }

    public async Task<Guid?> AuthenticateAsync(string? email, string? password, CancellationToken cancellationToken)
    {
        if (!TryEmail(email, out var trimmedEmail) || !IsPasswordBounded(password))
            return null;

        var user = await users.FindByEmailAsync(trimmedEmail.ToUpperInvariant(), cancellationToken);
        cancellationToken.ThrowIfCancellationRequested();
        var matches = passwords.Verify(password!, user?.PasswordHash);
        return matches ? user?.Id : null;
    }

    public Task<UserIdentity?> FindIdentityAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        users.FindIdentityAsync(subject.UserId, cancellationToken);

    private static bool TryEmail(string? email, out string trimmed)
    {
        trimmed = "";
        if (email is null || email.Length > 512 || email.Any(char.IsControl))
            return false;

        trimmed = email.Trim();
        return trimmed.Length is > 0 and <= MaxEmailLength &&
            MailAddress.TryCreate(trimmed, out var address) && address.Address == trimmed;
    }

    private static bool IsPasswordBounded(string? password) =>
        password is { Length: > 0 and <= 72 } && !password.Contains('\0') &&
        Encoding.UTF8.GetByteCount(password) <= 72;
}
