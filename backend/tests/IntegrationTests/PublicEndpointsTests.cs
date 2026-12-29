using System.Net;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace MacroMind.IntegrationTests;

public class PublicEndpointsTests
{
    private const string TestSigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";
    private const string TestOrigin = "https://app.example.test";

    private static void AddSyntheticAuthConfiguration(IWebHostBuilder builder) =>
        builder.ConfigureAppConfiguration((_, config) =>
            config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = TestSigningKey,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = TestOrigin
            }));
    [Fact]
    public async Task Health_is_public_and_reports_healthy_without_external_services()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Development");
                AddSyntheticAuthConfiguration(builder);
            });
        using var client = factory.CreateClient();

        using var response = await client.GetAsync("/api/health");

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal("application/json", response.Content.Headers.ContentType?.MediaType);
        var body = await response.Content.ReadAsStringAsync();
        using var json = JsonDocument.Parse(body);
        Assert.Single(json.RootElement.EnumerateObject());
        Assert.Equal("Healthy", json.RootElement.GetProperty("status").GetString());
    }

    [Fact]
    public async Task Readiness_without_dependencies_is_sanitized_json_503_even_when_html_is_requested()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Development");
                AddSyntheticAuthConfiguration(builder);
                builder.ConfigureAppConfiguration((_, config) =>
                    config.AddInMemoryCollection(new Dictionary<string, string?>
                    {
                        ["ConnectionStrings:MacroMind"] = null,
                        ["Redis:ConnectionString"] = null,
                        ["AuthRedis:ConnectionString"] = null
                    }));
            });
        using var client = factory.CreateClient();
        client.DefaultRequestHeaders.Accept.ParseAdd("text/html");

        using var response = await client.GetAsync("/api/health/ready");

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        Assert.Equal("application/json", response.Content.Headers.ContentType?.MediaType);
        using var json = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        Assert.Single(json.RootElement.EnumerateObject());
        Assert.Equal("Unhealthy", json.RootElement.GetProperty("status").GetString());
    }

    [Fact]
    public async Task OpenApi_document_is_valid_and_public_in_development()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Development");
                AddSyntheticAuthConfiguration(builder);
            });
        using var client = factory.CreateClient();

        using var response = await client.GetAsync("/openapi/v1.json");

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        using var json = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        Assert.True(json.RootElement.TryGetProperty("openapi", out var version));
        Assert.StartsWith("3.", version.GetString());
        Assert.True(json.RootElement.TryGetProperty("paths", out _));
        var paths = json.RootElement.GetProperty("paths");
        Assert.True(paths.TryGetProperty("/api/health", out var health));
        Assert.True(health.TryGetProperty("get", out _));
        Assert.Single(health.EnumerateObject());
        AssertJsonStatusSchema(json.RootElement, health.GetProperty("get"), "200");
        Assert.True(paths.TryGetProperty("/api/health/ready", out var readiness));
        AssertJsonStatusSchema(json.RootElement, readiness.GetProperty("get"), "200");
        AssertJsonStatusSchema(json.RootElement, readiness.GetProperty("get"), "503");
    }

    [Fact]
    public async Task Development_exposes_swagger_ui_and_openapi_json()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Development");
                AddSyntheticAuthConfiguration(builder);
            });
        using var client = factory.CreateClient();

        using var ui = await client.GetAsync("/swagger/index.html");
        using var document = await client.GetAsync("/openapi/v1.json");

        Assert.Equal(HttpStatusCode.OK, ui.StatusCode);
        Assert.Equal("text/html", ui.Content.Headers.ContentType?.MediaType);
        var uiBody = await ui.Content.ReadAsStringAsync();
        Assert.Contains("swagger-ui", uiBody, StringComparison.OrdinalIgnoreCase);
        Assert.Contains("index.js", uiBody, StringComparison.Ordinal);
        using var initializer = await client.GetAsync("/swagger/index.js");
        Assert.Equal(HttpStatusCode.OK, initializer.StatusCode);
        var initializerBody = await initializer.Content.ReadAsStringAsync();
        var configMatch = System.Text.RegularExpressions.Regex.Match(
            initializerBody, @"var\s+configObject\s*=\s*(\{.*?\})\s*;", System.Text.RegularExpressions.RegexOptions.Singleline);
        Assert.True(configMatch.Success, "Rendered Swagger UI index.js must contain its JSON configObject.");
        using var uiConfig = JsonDocument.Parse(configMatch.Groups[1].Value);
        var urls = uiConfig.RootElement.GetProperty("urls").EnumerateArray().ToArray();
        Assert.Single(urls);
        Assert.Equal("/openapi/v1.json", urls[0].GetProperty("url").GetString());
        Assert.Equal("none", uiConfig.RootElement.GetProperty("validatorUrl").GetString());
        using var asset = await client.GetAsync("/swagger/swagger-ui.css");
        Assert.Equal(HttpStatusCode.OK, asset.StatusCode);
        Assert.Equal("text/css", asset.Content.Headers.ContentType?.MediaType);
        Assert.Equal(HttpStatusCode.OK, document.StatusCode);
        Assert.Equal("application/json", document.Content.Headers.ContentType?.MediaType);
    }

    [Fact]
    public async Task OpenApi_and_swagger_ui_are_not_exposed_in_staging()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Staging");
                AddSyntheticAuthConfiguration(builder);
            });
        using var client = factory.CreateClient();

        using var document = await client.GetAsync("/openapi/v1.json");
        using var ui = await client.GetAsync("/swagger/index.html");
        using var asset = await client.GetAsync("/swagger/swagger-ui.css");

        Assert.Equal(HttpStatusCode.NotFound, document.StatusCode);
        Assert.Equal(HttpStatusCode.NotFound, ui.StatusCode);
        Assert.Equal(HttpStatusCode.NotFound, asset.StatusCode);
    }

    private static void AssertJsonStatusSchema(JsonElement document, JsonElement operation, string statusCode)
    {
        var response = operation.GetProperty("responses").GetProperty(statusCode);
        var schema = response.GetProperty("content").GetProperty("application/json").GetProperty("schema");
        if (schema.TryGetProperty("$ref", out var reference))
        {
            const string localSchemaPrefix = "#/components/schemas/";
            var pointer = reference.GetString();
            Assert.StartsWith(localSchemaPrefix, pointer, StringComparison.Ordinal);
            var schemaName = pointer![localSchemaPrefix.Length..]
                .Replace("~1", "/", StringComparison.Ordinal)
                .Replace("~0", "~", StringComparison.Ordinal);
            Assert.False(string.IsNullOrEmpty(schemaName));
            schema = document.GetProperty("components").GetProperty("schemas").GetProperty(schemaName);
        }

        Assert.True(schema.GetProperty("properties").TryGetProperty("status", out var status));
        Assert.Equal("string", status.GetProperty("type").GetString());
    }

    [Fact]
    public async Task Readiness_without_database_configuration_returns_sanitized_503()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Development");
                AddSyntheticAuthConfiguration(builder);
                builder.ConfigureAppConfiguration((_, config) =>
                    config.AddInMemoryCollection(new Dictionary<string, string?>
                    {
                        ["ConnectionStrings:MacroMind"] = null,
                        ["Redis:ConnectionString"] = null,
                        ["AuthRedis:ConnectionString"] = null
                    }));
            });
        using var client = factory.CreateClient();

        using var response = await client.GetAsync("/api/health/ready");

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        var body = await response.Content.ReadAsStringAsync();
        Assert.DoesNotContain("stack", body, StringComparison.OrdinalIgnoreCase);
        Assert.DoesNotContain("exception", body, StringComparison.OrdinalIgnoreCase);
        using var json = JsonDocument.Parse(body);
        Assert.Equal("Unhealthy", json.RootElement.GetProperty("status").GetString());
    }

    [Fact]
    public async Task OpenApi_document_is_not_exposed_in_production()
    {
        using var factory = new WebApplicationFactory<Program>()
            .WithWebHostBuilder(builder =>
            {
                builder.UseEnvironment("Production");
                AddSyntheticAuthConfiguration(builder);
            });
        using var client = factory.CreateClient();

        using var response = await client.GetAsync("/openapi/v1.json");

        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
        using var ui = await client.GetAsync("/swagger/index.html");
        using var asset = await client.GetAsync("/swagger/swagger-ui.css");
        Assert.Equal(HttpStatusCode.NotFound, ui.StatusCode);
        Assert.Equal(HttpStatusCode.NotFound, asset.StatusCode);
    }
}
