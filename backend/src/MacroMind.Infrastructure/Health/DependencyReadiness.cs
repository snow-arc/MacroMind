using System.Net;
using MacroMind.Application.Interfaces.Health;
using MacroMind.Infrastructure.Auth;
using Microsoft.Extensions.Configuration;
using Npgsql;
using StackExchange.Redis;

namespace MacroMind.Infrastructure.Health;

public sealed class DependencyReadiness(IConfiguration configuration) : IDependencyReadiness
{
    private const int DependencyTimeoutSeconds = 2;

    public async Task<bool> IsReadyAsync(CancellationToken cancellationToken)
    {
        var postgres = configuration.GetConnectionString("MacroMind");
        var redis = configuration["Redis:ConnectionString"];
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        deadline.CancelAfter(TimeSpan.FromSeconds(3));
        try
        {
            var results = await Task.WhenAll(
                string.IsNullOrWhiteSpace(postgres) ? Task.FromResult(false) : CheckPostgresAsync(postgres, deadline.Token),
                string.IsNullOrWhiteSpace(redis) ? Task.FromResult(false) : CheckRedisAsync(redis, deadline.Token),
                CheckAuthRedisAsync(deadline.Token)).WaitAsync(deadline.Token);
            deadline.Token.ThrowIfCancellationRequested();
            return results.All(ready => ready);
        }
        catch (OperationCanceledException) when (cancellationToken.IsCancellationRequested)
        {
            throw;
        }
        catch (Exception)
        {
            // Provider/configuration errors may include connection details. Do not expose or log them.
            return false;
        }
    }

    private async Task<bool> CheckAuthRedisAsync(CancellationToken cancellationToken)
    {
        var options = AuthRedisConfiguration.Parse(configuration);
        options.AbortOnConnectFail = true;
        options.ConnectRetry = 0;
        options.ConnectTimeout = DependencyTimeoutSeconds * 1000;
        options.AsyncTimeout = DependencyTimeoutSeconds * 1000;

        cancellationToken.ThrowIfCancellationRequested();
        using var connection = await ConnectionMultiplexer.ConnectAsync(options);
        return await AuthRedisConfiguration.IsVolatilePrimaryAsync(connection).WaitAsync(cancellationToken);
    }

    private static async Task<bool> CheckPostgresAsync(string connectionString, CancellationToken cancellationToken)
    {
        var options = new NpgsqlConnectionStringBuilder(connectionString)
        {
            Timeout = DependencyTimeoutSeconds,
            CommandTimeout = DependencyTimeoutSeconds,
            CancellationTimeout = 1000,
            Pooling = false,
            IncludeErrorDetail = false,
            LogParameters = false
        };

        await using var connection = new NpgsqlConnection(options.ConnectionString);
        await connection.OpenAsync(cancellationToken);
        await using var command = new NpgsqlCommand("SELECT 1", connection);
        return await command.ExecuteScalarAsync(cancellationToken) is 1;
    }

    private static async Task<bool> CheckRedisAsync(string connectionString, CancellationToken cancellationToken)
    {
        var options = ConfigurationOptions.Parse(connectionString);
        options.AbortOnConnectFail = true;
        options.ConnectRetry = 0;
        options.ConnectTimeout = DependencyTimeoutSeconds * 1000;
        options.AsyncTimeout = DependencyTimeoutSeconds * 1000;
        options.BacklogPolicy = BacklogPolicy.FailFast;

        cancellationToken.ThrowIfCancellationRequested();
        await UseParallelLoopbackEndpointsAsync(options, cancellationToken);
        cancellationToken.ThrowIfCancellationRequested();
        // ConnectAsync has no cancellation token. The caller bounds the wait; this
        // method still owns and disposes the connection if it finishes after that wait.
        using var connection = await ConnectionMultiplexer.ConnectAsync(options);
        cancellationToken.ThrowIfCancellationRequested();

        var pong = await connection.GetDatabase().ExecuteAsync("PING").WaitAsync(cancellationToken);
        return string.Equals((string?)pong, "PONG", StringComparison.Ordinal);
    }

    private static async Task UseParallelLoopbackEndpointsAsync(
        ConfigurationOptions options, CancellationToken cancellationToken)
    {
        // On Windows, a hostname socket can exhaust the connect budget on an
        // unbound ::1 before trying the IPv4-only Compose listener.
        if (!OperatingSystem.IsWindows() || options.EndPoints.Count != 1 ||
            options.EndPoints[0] is not DnsEndPoint endpoint ||
            !string.Equals(endpoint.Host, "localhost", StringComparison.OrdinalIgnoreCase) ||
            options.Tunnel is not null || options.Proxy != Proxy.None ||
            !string.IsNullOrEmpty(options.ServiceName))
            return;

        // The provider authenticates each connected endpoint. Don't send
        // plaintext credentials to an additional listener on the other address.
        if (!options.Ssl &&
            (!string.IsNullOrWhiteSpace(options.User) || !string.IsNullOrWhiteSpace(options.Password)))
            return;

        var addresses = await Dns.GetHostAddressesAsync(endpoint.Host, cancellationToken);
        if (addresses.Length != 2 || !addresses.Contains(IPAddress.Loopback) ||
            !addresses.Contains(IPAddress.IPv6Loopback))
            return;

        // Keep the configured certificate identity and let the provider connect
        // to both addresses concurrently under the same timeout.
        if (options.Ssl)
        {
            var sslHost = options.SslHost;
            options.SslHost = string.IsNullOrWhiteSpace(sslHost) ? endpoint.Host : sslHost;
        }
        options.SetDefaultPorts();
        var port = ((DnsEndPoint)options.EndPoints[0]).Port;
        options.EndPoints[0] = new IPEndPoint(addresses[0], port);
        options.EndPoints.Add(new IPEndPoint(addresses[1], port));
    }
}
