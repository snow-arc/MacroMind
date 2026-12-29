using System.Net;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace MacroMind.AuthIntegrationTests;

public sealed class ReadinessLiveTests
{
    private const string SigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";

    [Fact]
    public async Task Readiness_requires_all_dependencies_while_liveness_remains_independent()
    {
        var postgres = Required("MM002_TEST_POSTGRES");
        var redis = Required("MM002_TEST_REDIS");
        var authRedis = Required("MM002_TEST_AUTH_REDIS");

        using (var healthyFactory = CreateFactory(postgres, redis, authRedis))
        using (var client = healthyFactory.CreateClient())
        {
            using var ready = await client.GetAsync("/api/health/ready");
            Assert.Equal(HttpStatusCode.OK, ready.StatusCode);
            Assert.Equal("application/json", ready.Content.Headers.ContentType?.MediaType);
            AssertExactStatus(await ready.Content.ReadAsStringAsync(), "Healthy");

            using var live = await client.GetAsync("/api/health");
            Assert.Equal(HttpStatusCode.OK, live.StatusCode);
            Assert.Equal("application/json", live.Content.Headers.ContentType?.MediaType);
            AssertExactStatus(await live.Content.ReadAsStringAsync(), "Healthy");
        }

        foreach (var missing in new[] { "postgres", "redis", "authRedis" })
        {
            using var factory = CreateFactory(
                missing == "postgres" ? null : postgres,
                missing == "redis" ? null : redis,
                missing == "authRedis" ? null : authRedis);
            using var client = factory.CreateClient();

            using var live = await client.GetAsync("/api/health");
            Assert.Equal(HttpStatusCode.OK, live.StatusCode);
            AssertExactStatus(await live.Content.ReadAsStringAsync(), "Healthy");

            using var ready = await client.GetAsync("/api/health/ready");
            Assert.Equal(HttpStatusCode.ServiceUnavailable, ready.StatusCode);
            Assert.Equal("application/json", ready.Content.Headers.ContentType?.MediaType);
            AssertExactStatus(await ready.Content.ReadAsStringAsync(), "Unhealthy");
        }
    }

    private static WebApplicationFactory<Program> CreateFactory(string? postgres, string? redis, string? authRedis) =>
        new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(
                new Dictionary<string, string?>
                {
                    ["Auth:SigningKeyBase64"] = SigningKey,
                    ["Auth:Issuer"] = "macromind-readiness-tests",
                    ["Auth:Audience"] = "macromind-readiness-tests",
                    ["Auth:AllowedOrigins:0"] = "https://app.example.test",
                    ["ConnectionStrings:MacroMind"] = postgres,
                    ["Redis:ConnectionString"] = redis,
                    ["AuthRedis:ConnectionString"] = authRedis
                }));
        });

    private static string Required(string variable) =>
        Environment.GetEnvironmentVariable(variable) is { Length: > 0 } value
            ? value
            : throw new InvalidOperationException(
                $"Set {variable} to the dedicated disposable service fixture connection string.");

    private static void AssertExactStatus(string body, string expected)
    {
        using var json = JsonDocument.Parse(body);
        Assert.Single(json.RootElement.EnumerateObject());
        Assert.Equal(expected, json.RootElement.GetProperty("status").GetString());
    }
}
