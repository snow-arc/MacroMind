using System.Net;
using System.Text;
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Http.Metadata;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.Mvc.Controllers;
using Microsoft.AspNetCore.Routing;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Configuration;
using Xunit;

namespace MacroMind.IntegrationTests;

public sealed class ProfileContractTests
{
    private const string Origin = "https://app.example.test";
    private const string SigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";

    [Theory]
    [InlineData("GET", "/api/profile")]
    [InlineData("PUT", "/api/profile")]
    public async Task Profile_requires_authenticated_subject(string method, string path)
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var request = new HttpRequestMessage(new HttpMethod(method), path)
        {
            Content = method == "PUT"
                ? new StringContent("{}", Encoding.UTF8, "application/json")
                : null
        };

        using var response = await client.SendAsync(request);

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
    }

    [Theory]
    [InlineData("{")]
    [InlineData("{\"timeZone\":\"UTC\",\"ageYears\":20,\"heightCm\":170,\"weightKg\":70,\"biologicalSex\":null,\"goalPreference\":\"maintain\",\"leanMassKg\":null,\"userId\":\"forged\"}")]
    [InlineData("{\"timeZone\":\"UTC\",\"ageYears\":20,\"heightCm\":170,\"weightKg\":70,\"biologicalSex\":null,\"goalPreference\":\"maintain\",\"leanMassKg\":null,\"ageYears\":21}")]
    public async Task Anonymous_malformed_or_forged_profile_write_is_rejected_before_persistence(string body)
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var request = new HttpRequestMessage(HttpMethod.Put, "/api/profile")
        {
            Content = new StringContent(body, Encoding.UTF8, "application/json")
        };

        using var response = await client.SendAsync(request);

        // Authentication must run before request validation or any database access.
        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
        AssertNoStore(response);
    }

    [Theory]
    [InlineData("{")]
    [InlineData("null")]
    [InlineData("{\"unknown\":true}")]
    [InlineData("{\"timeZone\":\"UTC\",\"timeZone\":\"UTC\"}")]
    public async Task Anonymous_malformed_profile_request_stays_unauthorized_and_uncached(string body)
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var request = new HttpRequestMessage(HttpMethod.Put, "/api/profile?unexpected=1")
        {
            Content = new StringContent(body, Encoding.UTF8, "application/json")
        };

        using var response = await client.SendAsync(request);

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
        AssertNoStore(response);
    }

    [Fact]
    public async Task Profile_origin_guard_handles_no_origin_and_rejects_multiple_or_hostile_origins()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var noOrigin = await client.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.Unauthorized, noOrigin.StatusCode);
        AssertNoStore(noOrigin);

        using var multiple = new HttpRequestMessage(HttpMethod.Get, "/api/profile");
        multiple.Headers.TryAddWithoutValidation("Origin", new[] { Origin, Origin });
        using var multipleResponse = await client.SendAsync(multiple);
        Assert.Equal(HttpStatusCode.Forbidden, multipleResponse.StatusCode);
        AssertNoStore(multipleResponse);

        using var hostile = new HttpRequestMessage(HttpMethod.Get, "/api/profile");
        hostile.Headers.Add("Origin", "https://hostile.example.test");
        using var hostileResponse = await client.SendAsync(hostile);
        Assert.Equal(HttpStatusCode.Forbidden, hostileResponse.StatusCode);
        AssertNoStore(hostileResponse);
    }

    [Fact]
    public async Task Profile_cache_headers_do_not_capture_health_or_auth_routing()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();

        using var health = await client.GetAsync("/api/health");
        Assert.Equal(HttpStatusCode.OK, health.StatusCode);
        Assert.False(HasNoStore(health));

        using var auth = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, auth.StatusCode);
        AssertNoStore(auth); // Auth owns this header independently of profile middleware.
    }

    [Fact]
    public void Health_and_profile_actions_are_controller_backed_and_auth_has_exact_routes()
    {
        using var factory = CreateFactory();
        var endpoints = factory.Services.GetRequiredService<Microsoft.AspNetCore.Routing.EndpointDataSource>()
            .Endpoints.OfType<RouteEndpoint>().ToArray();

        static bool IsControllerBacked(RouteEndpoint endpoint) =>
            endpoint.Metadata.GetMetadata<ControllerActionDescriptor>() is not null;

        static RouteEndpoint EndpointFor(IEnumerable<RouteEndpoint> routes, string path, string method) =>
            routes.Single(endpoint =>
                string.Equals(endpoint.RoutePattern.RawText?.Trim('/'), path.Trim('/'), StringComparison.OrdinalIgnoreCase) &&
                endpoint.Metadata.GetMetadata<HttpMethodMetadata>()?.HttpMethods.Contains(method, StringComparer.OrdinalIgnoreCase) == true);

        Assert.True(IsControllerBacked(EndpointFor(endpoints, "/api/profile", "GET")));
        Assert.True(IsControllerBacked(EndpointFor(endpoints, "/api/profile", "PUT")));
        static string? NormalizedRoute(RouteEndpoint endpoint) =>
            endpoint.RoutePattern.RawText?.TrimStart('/');

        var authRoutes = endpoints.Where(endpoint =>
            NormalizedRoute(endpoint)?.StartsWith("api/auth/", StringComparison.OrdinalIgnoreCase) == true)
            .Select(endpoint => (Path: NormalizedRoute(endpoint), Method:
                endpoint.Metadata.GetMetadata<HttpMethodMetadata>()?.HttpMethods.SingleOrDefault()))
            .OrderBy(route => route.Path, StringComparer.Ordinal)
            .ToArray();
        Assert.Equal(new[]
        {
            ("api/auth/login", "POST"),
            ("api/auth/logout", "POST"),
            ("api/auth/me", "GET"),
            ("api/auth/refresh", "POST"),
            ("api/auth/register", "POST")
        }.OrderBy(route => route.Item1, StringComparer.Ordinal),
            authRoutes.Select(route => (route.Path!, route.Method!)).OrderBy(route => route.Item1, StringComparer.Ordinal));
        Assert.All(authRoutes, route => Assert.True(IsControllerBacked(EndpointFor(endpoints, route.Path!, route.Method!))));
        foreach (var route in authRoutes.Where(route =>
                     route.Path is "api/auth/register" or "api/auth/login" or "api/auth/refresh"))
            Assert.NotNull(EndpointFor(endpoints, route.Path!, route.Method!)
                .Metadata.GetMetadata<IAllowAnonymous>());
        foreach (var route in authRoutes.Where(route =>
                     route.Path is "api/auth/me" or "api/auth/logout"))
        {
            var authorization = EndpointFor(endpoints, route.Path!, route.Method!)
                .Metadata.GetOrderedMetadata<IAuthorizeData>();
            Assert.Contains(authorization, data => data.Policy == "AuthSubject");
        }
        foreach (var route in authRoutes.Where(route =>
                     route.Path is "api/auth/register" or "api/auth/login"))
        {
            var accepts = EndpointFor(endpoints, route.Path!, route.Method!)
                .Metadata.GetMetadata<IAcceptsMetadata>();
            Assert.NotNull(accepts);
            Assert.Contains("application/json", accepts!.ContentTypes, StringComparer.OrdinalIgnoreCase);
        }
        Assert.Null(EndpointFor(endpoints, "api/auth/refresh", "POST").Metadata.GetMetadata<IAcceptsMetadata>());
        Assert.True(IsControllerBacked(EndpointFor(endpoints, "/api/health", "GET")));
        Assert.True(IsControllerBacked(EndpointFor(endpoints, "/api/health/ready", "GET")));
    }

    [Fact]
    public async Task Configured_origin_is_allowed_and_hostile_origin_is_not()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var allowed = Preflight(Origin);
        using var allowedResponse = await client.SendAsync(allowed);
        Assert.Equal(Origin, allowedResponse.Headers.GetValues("Access-Control-Allow-Origin").Single());

        using var hostile = Preflight("https://hostile.example.test");
        using var hostileResponse = await client.SendAsync(hostile);
        Assert.False(hostileResponse.Headers.Contains("Access-Control-Allow-Origin"));
    }

    private static HttpRequestMessage Preflight(string origin)
    {
        var request = new HttpRequestMessage(HttpMethod.Options, "/api/profile");
        request.Headers.Add("Origin", origin);
        request.Headers.Add("Access-Control-Request-Method", "PUT");
        request.Headers.Add("Access-Control-Request-Headers", "authorization,content-type");
        return request;
    }

    private static WebApplicationFactory<Program> CreateFactory() =>
        new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = SigningKey,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = null,
                ["Redis:ConnectionString"] = null,
                ["AuthRedis:ConnectionString"] = null
            }));
        });

    private static void AssertNoStore(HttpResponseMessage response) =>
        Assert.True(HasNoStore(response), $"Expected no-store; received {response.Headers.CacheControl}.");

    private static bool HasNoStore(HttpResponseMessage response)
    {
        var value = response.Headers.CacheControl?.ToString() ??
            (response.Content.Headers.TryGetValues("Cache-Control", out var contentValues)
                ? string.Join(",", contentValues)
                : "");
        return value.Split(',').Any(part => string.Equals(part.Trim(), "no-store", StringComparison.OrdinalIgnoreCase));
    }
}
