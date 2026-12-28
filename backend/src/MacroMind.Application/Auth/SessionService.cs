using System.Security.Cryptography;
using System.Text;

namespace MacroMind.Application.Auth;

public sealed class SessionService(IAuthSessionStore store)
{
    public static readonly TimeSpan Lifetime = TimeSpan.FromDays(7);

    public async Task<SessionGrant> StartAsync(Guid userId, CancellationToken cancellationToken)
    {
        var subject = new AuthSubject(userId, Guid.NewGuid());
        var credential = NewCredential(subject);
        if (!await store.CreateAsync(subject, Hash(credential), cancellationToken))
            throw new AuthDependencyUnavailableException();
        return new SessionGrant(subject, credential);
    }

    public async Task<SessionGrant?> RefreshAsync(string? credential, CancellationToken cancellationToken)
    {
        // The client treats this as opaque. The two identifiers only locate and bind the Redis record.
        if (credential is not { Length: 130 } || credential[32] != '.' || credential[65] != '.' ||
            !Guid.TryParseExact(credential.AsSpan(0, 32), "N", out var sessionId) || sessionId == Guid.Empty ||
            !Guid.TryParseExact(credential.AsSpan(33, 32), "N", out var userId) || userId == Guid.Empty ||
            !ContainsOnlyHex(credential.AsSpan(66)))
            return null;

        var subject = new AuthSubject(userId, sessionId);
        var next = NewCredential(subject);
        return await store.RotateAsync(subject, Hash(credential), Hash(next), cancellationToken)
            ? new SessionGrant(subject, next)
            : null;
    }

    public Task<bool> RevokeAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        store.RevokeAsync(subject, cancellationToken);

    private static bool ContainsOnlyHex(ReadOnlySpan<char> value)
    {
        foreach (var c in value)
            if (!char.IsAsciiHexDigit(c))
                return false;
        return true;
    }

    private static string NewCredential(AuthSubject subject) =>
        $"{subject.SessionId:N}.{subject.UserId:N}.{Convert.ToHexString(RandomNumberGenerator.GetBytes(32))}";

    private static string Hash(string credential) =>
        Convert.ToHexString(SHA256.HashData(Encoding.ASCII.GetBytes(credential)));
}

public sealed record SessionGrant(AuthSubject Subject, string RefreshToken);
