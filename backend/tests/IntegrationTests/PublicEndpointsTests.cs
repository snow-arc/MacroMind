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
    public async Task OpenApi_auth_operations_preserve_baseline_contract_metadata()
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
        using var document = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        var paths = document.RootElement.GetProperty("paths");

        var authRoutes = paths.EnumerateObject()
            .Where(path => path.Name.StartsWith("/api/auth/", StringComparison.Ordinal))
            .SelectMany(path => path.Value.EnumerateObject()
                .Select(operation => (Path: path.Name, Method: operation.Name)))
            .OrderBy(route => route.Path, StringComparer.Ordinal)
            .ThenBy(route => route.Method, StringComparer.Ordinal)
            .ToArray();
        Assert.Equal(new[]
        {
            ("/api/auth/login", "post"),
            ("/api/auth/logout", "post"),
            ("/api/auth/me", "get"),
            ("/api/auth/refresh", "post"),
            ("/api/auth/register", "post")
        }.OrderBy(route => route.Item1, StringComparer.Ordinal)
            .ThenBy(route => route.Item2, StringComparer.Ordinal),
            authRoutes);

        var registerOperation = paths.GetProperty("/api/auth/register").GetProperty("post");
        var loginOperation = paths.GetProperty("/api/auth/login").GetProperty("post");
        var refreshOperation = paths.GetProperty("/api/auth/refresh").GetProperty("post");
        var logoutOperation = paths.GetProperty("/api/auth/logout").GetProperty("post");
        var meOperation = paths.GetProperty("/api/auth/me").GetProperty("get");

        AssertResponseSchema(document.RootElement, registerOperation, "201", ("id", "string", false), ("name", "string", false), ("email", "string", false));
        AssertResponseSchema(document.RootElement, loginOperation, "200", ("accessToken", "string", false), ("refreshToken", "string", false));
        AssertResponseSchema(document.RootElement, refreshOperation, "200", ("accessToken", "string", false), ("refreshToken", "string", false));
        AssertResponseSchema(document.RootElement, meOperation, "200", ("id", "string", false), ("name", "string", false), ("email", "string", false));
        Assert.True(logoutOperation.GetProperty("responses").TryGetProperty("204", out _));

        AssertRequestSchema(document.RootElement, registerOperation, ("name", "string", true), ("email", "string", true), ("password", "string", true));
        AssertRequestSchema(document.RootElement, loginOperation, ("email", "string", true), ("password", "string", true));
        Assert.False(refreshOperation.TryGetProperty("requestBody", out _));
        Assert.Contains("Send JSON", refreshOperation.GetProperty("description").GetString(), StringComparison.Ordinal);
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

    private static void AssertResponseSchema(
        JsonElement document,
        JsonElement operation,
        string statusCode,
        params (string Name, string Type, bool Nullable)[] properties)
    {
        var response = operation.GetProperty("responses").GetProperty(statusCode);
        var content = response.GetProperty("content");
        Assert.True(content.TryGetProperty("application/json", out var json), $"Response {statusCode} must document application/json.");
        AssertSchemaProperties(document, json.GetProperty("schema"), properties);
    }

    private static void AssertRequestSchema(
        JsonElement document,
        JsonElement operation,
        params (string Name, string Type, bool Nullable)[] properties)
    {
        var content = operation.GetProperty("requestBody").GetProperty("content");
        Assert.True(content.TryGetProperty("application/json", out var json), "Auth request must document application/json.");
        AssertSchemaProperties(document, json.GetProperty("schema"), properties);
    }

    private static void AssertSchemaProperties(
        JsonElement document,
        JsonElement schema,
        (string Name, string Type, bool Nullable)[] properties)
    {
        while (schema.TryGetProperty("$ref", out var reference))
        {
            const string prefix = "#/components/schemas/";
            var pointer = reference.GetString();
            Assert.StartsWith(prefix, pointer, StringComparison.Ordinal);
            var name = pointer![prefix.Length..].Replace("~1", "/", StringComparison.Ordinal)
                .Replace("~0", "~", StringComparison.Ordinal);
            schema = document.GetProperty("components").GetProperty("schemas").GetProperty(name);
        }

        var documentedProperties = schema.GetProperty("properties");
        Assert.Equal(properties.Select(property => property.Name).OrderBy(name => name, StringComparer.Ordinal),
            documentedProperties.EnumerateObject().Select(property => property.Name).OrderBy(name => name, StringComparer.Ordinal));
        foreach (var (name, type, nullable) in properties)
        {
            var propertySchema = documentedProperties.GetProperty(name);
            var declaredType = propertySchema.GetProperty("type");
            bool actualNullable;
            if (declaredType.ValueKind == JsonValueKind.String)
            {
                Assert.Equal(type, declaredType.GetString());
                actualNullable = propertySchema.TryGetProperty("nullable", out var nullableValue) &&
                    nullableValue.ValueKind == JsonValueKind.True;
            }
            else
            {
                Assert.Equal(JsonValueKind.Array, declaredType.ValueKind);
                var types = declaredType.EnumerateArray().Select(item => item.GetString()).ToArray();
                Assert.Equal((nullable ? new[] { type, "null" } : new[] { type })
                    .OrderBy(value => value, StringComparer.Ordinal),
                    types.OrderBy(value => value, StringComparer.Ordinal));
                actualNullable = types.Contains("null", StringComparer.Ordinal);
            }

            Assert.Equal(nullable, actualNullable);
        }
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
