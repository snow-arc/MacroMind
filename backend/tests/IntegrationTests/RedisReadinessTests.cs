using System.Net;
using System.Net.Sockets;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace MacroMind.IntegrationTests;

public sealed class RedisReadinessTests
{
    private const string TestSigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";
    [Fact]
    public async Task Readiness_returns_sanitized_503_when_redis_accepts_but_never_replies()
    {
        using var redisPeer = new TcpListener(IPAddress.Loopback, 0);
        redisPeer.Start();
        var redisPort = ((IPEndPoint)redisPeer.LocalEndpoint).Port;
        using var stopPeer = new CancellationTokenSource();
        var peerAccepted = new TaskCompletionSource(TaskCreationOptions.RunContinuationsAsynchronously);
        var peerTask = HoldAcceptedConnectionAsync(redisPeer, peerAccepted, stopPeer.Token);

        try
        {
            using var factory = new WebApplicationFactory<Program>()
                .WithWebHostBuilder(builder =>
                {
                    builder.UseEnvironment("Development");
                    builder.ConfigureAppConfiguration((_, config) =>
                        config.AddInMemoryCollection(new Dictionary<string, string?>
                        {
                            ["Auth:SigningKeyBase64"] = TestSigningKey,
                            ["Auth:Issuer"] = "macromind-tests",
                            ["Auth:Audience"] = "macromind-tests",
                            ["Auth:AllowedOrigins:0"] = "https://app.example.test",
                            ["AuthRedis:ConnectionString"] = $"127.0.0.1:{redisPort},connectTimeout=1000",
                            ["ConnectionStrings:MacroMind"] =
                                "Host=127.0.0.1;Port=1;Database=readiness_test;Username=test;Password=test",
                            ["Redis:ConnectionString"] = $"127.0.0.1:{redisPort},connectTimeout=1000"
                        }));
                });
            using var client = factory.CreateClient();

            var timer = System.Diagnostics.Stopwatch.StartNew();
            using var response = await client.GetAsync("/api/health/ready");
            timer.Stop();

            Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
            Assert.True(timer.Elapsed < TimeSpan.FromSeconds(5),
                $"Readiness exceeded its bounded failure window ({timer.Elapsed}).");
            await peerAccepted.Task.WaitAsync(TimeSpan.FromSeconds(4));
            Assert.True(peerAccepted.Task.IsCompletedSuccessfully,
                "Readiness did not connect to the configured Redis TCP peer.");
            Assert.Equal("{\"status\":\"Unhealthy\"}", await response.Content.ReadAsStringAsync());
        }
        finally
        {
            stopPeer.Cancel();
            redisPeer.Stop();
            try { await peerTask; }
            catch (OperationCanceledException) { }
            catch (SocketException) { }
        }
    }

    private static async Task HoldAcceptedConnectionAsync(
        TcpListener listener,
        TaskCompletionSource peerAccepted,
        CancellationToken cancellationToken)
    {
        using var client = await listener.AcceptTcpClientAsync(cancellationToken);
        peerAccepted.TrySetResult();
        await Task.Delay(Timeout.InfiniteTimeSpan, cancellationToken);
    }
}
