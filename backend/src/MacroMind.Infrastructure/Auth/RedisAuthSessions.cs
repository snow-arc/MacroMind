using MacroMind.Application.Auth;
using Microsoft.Extensions.Configuration;
using StackExchange.Redis;

namespace MacroMind.Infrastructure.Auth;

internal sealed class RedisAuthSessions(IConfiguration configuration) : IAuthSessionStore, IDisposable
{
    private const CommandFlags Primary = CommandFlags.DemandMaster;
    private const int TimeoutMs = 1500;
    private const string RotateScript = """
        if redis.call('GET', KEYS[1]) ~= ARGV[1] or redis.call('PTTL', KEYS[1]) <= 0 then
            return 0
        end
        if redis.call('SET', KEYS[1], ARGV[2], 'XX', 'KEEPTTL') then
            return 1
        end
        return 0
        """;
    private const string RevokeScript = """
        local current = redis.call('GET', KEYS[1])
        if not current or string.sub(current, 1, 33) ~= ARGV[1] then return 0 end
        return redis.call('DEL', KEYS[1])
        """;

    private readonly object _gate = new();
    private Task<ConnectionMultiplexer>? _connection;
    private bool _disposed;

    public Task<bool> CreateAsync(AuthSubject subject, string credentialHash, CancellationToken cancellationToken) =>
        ExecuteAsync(db => db.StringSetAsync(Key(subject), Value(subject, credentialHash),
            expiry: SessionService.Lifetime, when: When.NotExists, flags: Primary), cancellationToken);

    public Task<bool> RotateAsync(AuthSubject subject, string currentHash, string nextHash,
        CancellationToken cancellationToken) =>
        ExecuteAsync(async db => (long)await db.ScriptEvaluateAsync(RotateScript, [Key(subject)],
            [Value(subject, currentHash), Value(subject, nextHash)], Primary) == 1, cancellationToken);

    public Task<bool> IsActiveAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        ExecuteAsync(async db =>
        {
            string? value = await db.StringGetAsync(Key(subject), Primary);
            return value is { Length: 97 } && value.StartsWith(UserPrefix(subject), StringComparison.Ordinal);
        }, cancellationToken);

    public Task<bool> RevokeAsync(AuthSubject subject, CancellationToken cancellationToken) =>
        ExecuteAsync(async db => (long)await db.ScriptEvaluateAsync(RevokeScript, [Key(subject)],
            [UserPrefix(subject)], Primary) == 1, cancellationToken);

    private static RedisKey Key(AuthSubject subject) => $"macromind:auth:session:{subject.SessionId:N}";
    private static string UserPrefix(AuthSubject subject) => $"{subject.UserId:N}:";
    private static RedisValue Value(AuthSubject subject, string hash) => UserPrefix(subject) + hash;

    private async Task<bool> ExecuteAsync(Func<IDatabase, Task<bool>> operation, CancellationToken cancellationToken)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        deadline.CancelAfter(TimeSpan.FromMilliseconds(TimeoutMs));
        try
        {
            deadline.Token.ThrowIfCancellationRequested();
            var connection = await GetConnectionAsync().WaitAsync(deadline.Token);
            if (!await AuthRedisConfiguration.IsVolatilePrimaryAsync(connection).WaitAsync(deadline.Token))
                throw new AuthDependencyUnavailableException();
            deadline.Token.ThrowIfCancellationRequested();
            return await operation(connection.GetDatabase()).WaitAsync(deadline.Token);
        }
        catch (OperationCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            throw new AuthDependencyUnavailableException();
        }
        catch (Exception exception) when (exception is RedisException or TimeoutException or ArgumentException
            or InvalidOperationException)
        {
            throw new AuthDependencyUnavailableException();
        }
    }

    private Task<ConnectionMultiplexer> GetConnectionAsync()
    {
        lock (_gate)
        {
            ObjectDisposedException.ThrowIf(_disposed, this);
            if (_connection is null || _connection.IsFaulted || _connection.IsCanceled)
            {
                var options = AuthRedisConfiguration.Parse(configuration);
                options.AbortOnConnectFail = false; // Recover the multiplexer, not any failed command.
                options.ConnectRetry = 0;
                options.ConnectTimeout = TimeoutMs;
                options.AsyncTimeout = TimeoutMs;
                _connection = ConnectionMultiplexer.ConnectAsync(options);
            }
            return _connection;
        }
    }

    public void Dispose()
    {
        lock (_gate)
        {
            _disposed = true;
            if (_connection is not null)
            {
                _ = _connection.ContinueWith(
                    task =>
                    {
                        if (task.IsCompletedSuccessfully)
                            task.Result.Dispose();
                        else
                            _ = task.Exception;
                    }, TaskScheduler.Default);
            }
        }
    }
}
