using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.Logging;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;
using Npgsql;
using System.Net.Sockets;
using System.Collections.Concurrent;
using Xunit;

namespace MacroMind.AuthIntegrationTests;

public sealed class AuthContractTests
{
    private const string Origin = "https://app.example.test";
    private const string SigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";

    [Fact]
    public async Task Missing_signing_key_fails_application_startup()
    {
        using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = null,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = null,
                ["Redis:ConnectionString"] = null
            }));
        });

        var exception = await Record.ExceptionAsync(async () =>
        {
            using var client = factory.CreateClient();
            using var response = await client.GetAsync("/api/health");
        });

        Assert.NotNull(exception);
    }

    [Fact]
    public async Task Weak_signing_key_fails_application_startup()
    {
        using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = Convert.ToBase64String(Encoding.UTF8.GetBytes("weak")),
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = null,
                ["Redis:ConnectionString"] = null
            }));
        });

        var exception = await Record.ExceptionAsync(async () =>
        {
            using var client = factory.CreateClient();
            using var response = await client.GetAsync("/api/health");
        });

        Assert.NotNull(exception);
    }

    [Fact]
    public async Task Anonymous_identity_and_cookie_only_authentication_are_rejected_without_cookies()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();

        using var anonymous = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, anonymous.StatusCode);
        AssertNoStore(anonymous);

        client.DefaultRequestHeaders.Add("Cookie", "refreshToken=synthetic-cookie-value");
        using var cookieOnly = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, cookieOnly.StatusCode);
        Assert.Empty(cookieOnly.Headers.TryGetValues("Set-Cookie", out var cookies) ? cookies : []);
    }

    [Fact]
    public async Task Malformed_refresh_and_anonymous_logout_are_rejected_without_credentials()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();

        using var refresh = await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken = "" });
        Assert.Equal(HttpStatusCode.Unauthorized, refresh.StatusCode);
        AssertNoStore(refresh);
        Assert.Empty(refresh.Headers.TryGetValues("Set-Cookie", out var cookies) ? cookies : []);

        using var logout = await client.PostAsync("/api/auth/logout", new StringContent("{}", Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.Unauthorized, logout.StatusCode);
        AssertNoStore(logout);
    }

    [Fact]
    public async Task Refresh_malformed_payloads_are_empty_401_responses()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        var malformed = new[]
        {
            new StringContent("{}", Encoding.UTF8, "application/json"),
            new StringContent("{\"refreshToken\":42}", Encoding.UTF8, "application/json"),
            new StringContent("{", Encoding.UTF8, "application/json"),
            new StringContent(new string('x', 4097), Encoding.UTF8, "application/json"),
            new StringContent("{}", Encoding.UTF8, "text/plain")
        };

        foreach (var content in malformed)
        {
            using (content)
            using (var request = new HttpRequestMessage(HttpMethod.Post, "/api/auth/refresh") { Content = content })
            {
                request.Headers.Accept.ParseAdd("text/plain");
                using var response = await client.SendAsync(request);
                Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
                Assert.Equal(string.Empty, await response.Content.ReadAsStringAsync());
                AssertNoStore(response);
            }
        }

        using var absentBody = await client.PostAsync("/api/auth/refresh", content: null);
        Assert.Equal(HttpStatusCode.Unauthorized, absentBody.StatusCode);
        Assert.Equal(string.Empty, await absentBody.Content.ReadAsStringAsync());
        AssertNoStore(absentBody);
    }

    [Fact]
    public async Task Register_and_login_wrong_media_type_are_manual_empty_415_responses()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        foreach (var path in new[] { "/api/auth/register", "/api/auth/login" })
        {
            using var request = new HttpRequestMessage(HttpMethod.Post, path)
            {
                Content = new StringContent("{}", Encoding.UTF8, "text/plain")
            };
            request.Headers.Accept.ParseAdd("text/plain");
            using var response = await client.SendAsync(request);
            Assert.Equal(HttpStatusCode.UnsupportedMediaType, response.StatusCode);
            Assert.Equal(string.Empty, await response.Content.ReadAsStringAsync());
            AssertNoStore(response);

            using var absentBody = await client.PostAsync(path, content: null);
            Assert.Equal(HttpStatusCode.UnsupportedMediaType, absentBody.StatusCode);
            Assert.Equal(string.Empty, await absentBody.Content.ReadAsStringAsync());
            AssertNoStore(absentBody);
        }
    }

    [Fact]
    public async Task Login_json_size_limit_distinguishes_exact_cap_from_over_cap()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        var exactLimitJson = "{}" + new string(' ', 4094);
        var overLimitJson = "{}" + new string(' ', 4095);
        Assert.Equal(4096, Encoding.UTF8.GetByteCount(exactLimitJson));
        Assert.Equal(4097, Encoding.UTF8.GetByteCount(overLimitJson));
        using var atLimitRequest = new HttpRequestMessage(HttpMethod.Post, "/api/auth/login")
        {
            Content = new StringContent(exactLimitJson, Encoding.UTF8, "application/json")
        };
        atLimitRequest.Headers.Accept.ParseAdd("text/plain");
        using var atLimit = await client.SendAsync(atLimitRequest);
        Assert.Equal(HttpStatusCode.Unauthorized, atLimit.StatusCode);
        Assert.Equal(string.Empty, await atLimit.Content.ReadAsStringAsync());
        AssertNoStore(atLimit);

        using var overLimitRequest = new HttpRequestMessage(HttpMethod.Post, "/api/auth/login")
        {
            Content = new StringContent(overLimitJson, Encoding.UTF8, "application/json")
        };
        overLimitRequest.Headers.Accept.ParseAdd("text/plain");
        using var overLimit = await client.SendAsync(overLimitRequest);
        Assert.Equal(HttpStatusCode.BadRequest, overLimit.StatusCode);
        Assert.Equal(string.Empty, await overLimit.Content.ReadAsStringAsync());
        AssertNoStore(overLimit);
    }

    [Fact]
    public async Task Refresh_json_size_limit_distinguishes_dependency_error_from_over_cap_rejection()
    {
        using var factory = CreateFactory(disableAuthRedis: true);
        using var client = factory.CreateClient();
        var syntheticCredential = $"{Guid.NewGuid():N}.{Guid.NewGuid():N}.{new string('a', 64)}";
        var json = JsonSerializer.Serialize(new { refreshToken = syntheticCredential });
        Assert.True(Encoding.UTF8.GetByteCount(json) < 4096);
        Assert.Equal(4096, Encoding.UTF8.GetByteCount(json + new string(' ', 4096 - json.Length)));
        Assert.Equal(4097, Encoding.UTF8.GetByteCount(json + new string(' ', 4097 - json.Length)));

        using var atLimit = await client.PostAsync("/api/auth/refresh",
            new StringContent(json + new string(' ', 4096 - json.Length), Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.ServiceUnavailable, atLimit.StatusCode);
        AssertNoStore(atLimit);
        Assert.Equal("application/problem+json", atLimit.Content.Headers.ContentType?.MediaType);
        var problemBody = await atLimit.Content.ReadAsStringAsync();
        Assert.DoesNotContain("exception", problemBody, StringComparison.OrdinalIgnoreCase);
        Assert.DoesNotContain("redis", problemBody, StringComparison.OrdinalIgnoreCase);

        using var overLimit = await client.PostAsync("/api/auth/refresh",
            new StringContent(json + new string(' ', 4097 - json.Length), Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.Unauthorized, overLimit.StatusCode);
        Assert.Equal(string.Empty, await overLimit.Content.ReadAsStringAsync());
        AssertNoStore(overLimit);
    }

    [Theory]
    [InlineData("/api/auth/register", 3, HttpStatusCode.BadRequest)]
    [InlineData("/api/auth/login", 5, HttpStatusCode.BadRequest)]
    [InlineData("/api/auth/refresh", 12, HttpStatusCode.Unauthorized)]
    public async Task Invalid_json_consumes_each_auth_route_fixed_window_budget(
        string path, int permitLimit, HttpStatusCode malformedStatus)
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();

        for (var requestNumber = 0; requestNumber < permitLimit; requestNumber++)
        {
            using var malformed = await client.PostAsync(path,
                new StringContent("{", Encoding.UTF8, "application/json"));
            Assert.Equal(malformedStatus, malformed.StatusCode);
            AssertNoStore(malformed);
        }

        using var limited = await client.PostAsync(path,
            new StringContent("{", Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.TooManyRequests, limited.StatusCode);
        AssertNoStore(limited);
    }

    [Fact]
    public async Task General_redis_is_not_used_as_auth_session_store_when_dedicated_auth_redis_is_missing()
    {
        using var peer = new TcpListener(IPAddress.Loopback, 0);
        peer.Start();
        var port = ((IPEndPoint)peer.LocalEndpoint).Port;
        using var factory = new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = SigningKey,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = null,
                ["Redis:ConnectionString"] = $"127.0.0.1:{port},connectTimeout=1000",
                ["AuthRedis:ConnectionString"] = null
            }));
        });
        using var client = factory.CreateClient();
        var token = $"{Guid.NewGuid():N}.{Guid.NewGuid():N}.{new string('a', 64)}";
        using var response = await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken = token });

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        AssertNoStore(response);
        Assert.Equal("application/problem+json", response.Content.Headers.ContentType?.MediaType);
        using var problem = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        Assert.Equal(503, problem.RootElement.GetProperty("status").GetInt32());
        Assert.Equal("Authentication temporarily unavailable.", problem.RootElement.GetProperty("title").GetString());
        var body = problem.RootElement.GetRawText();
        Assert.DoesNotContain("127.0.0.1", body, StringComparison.Ordinal);
        Assert.DoesNotContain(port.ToString(), body, StringComparison.Ordinal);
        Assert.DoesNotContain("exception", body, StringComparison.OrdinalIgnoreCase);
        Assert.False(peer.Pending(), "Auth session operations must not connect to the general Redis endpoint.");
    }

    [Fact]
    public async Task CORS_allows_only_configured_origin_and_rejects_form_auth_writes()
    {
        using var factory = CreateFactory();
        using var client = factory.CreateClient();
        using var allowed = new HttpRequestMessage(HttpMethod.Options, "/api/auth/login");
        allowed.Headers.Add("Origin", Origin);
        allowed.Headers.Add("Access-Control-Request-Method", "POST");
        using var allowedResponse = await client.SendAsync(allowed);
        Assert.Equal(Origin, allowedResponse.Headers.GetValues("Access-Control-Allow-Origin").Single());

        using var hostile = new HttpRequestMessage(HttpMethod.Options, "/api/auth/login");
        hostile.Headers.Add("Origin", "https://hostile.example.test");
        hostile.Headers.Add("Access-Control-Request-Method", "POST");
        using var hostileResponse = await client.SendAsync(hostile);
        Assert.False(hostileResponse.Headers.Contains("Access-Control-Allow-Origin"));

        using var form = await client.PostAsync("/api/auth/login", new StringContent("email=x%40example.test&password=synthetic", Encoding.UTF8, "application/x-www-form-urlencoded"));
        Assert.True((int)form.StatusCode >= 400);
    }

    [Fact]
    public async Task Registration_and_rotation_contract_is_enforced_against_isolated_real_dependencies()
    {
        var logs = new BufferedLoggerProvider();
        using var factory = CreateFactory(requireDependencies: true, loggerProvider: logs, verbosePostgresErrors: true);
        using var client = factory.CreateClient();
        var suffix = Guid.NewGuid().ToString("N");
        var email = $"user-{suffix}@example.test";
        using var registration = await client.PostAsJsonAsync("/api/auth/register", new { name = "Synthetic User", email, password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.Created, registration.StatusCode);
        AssertNoStore(registration);
        using var registrationJson = JsonDocument.Parse(await registration.Content.ReadAsStringAsync());
        Assert.Equal(new[] { "email", "id", "name" },
            registrationJson.RootElement.EnumerateObject().Select(x => x.Name).OrderBy(name => name, StringComparer.Ordinal).ToArray());
        Assert.DoesNotContain("Synthetic-password-938!", registrationJson.RootElement.ToString(), StringComparison.Ordinal);

        var secondEmail = $"second-{suffix}@example.test";
        using var secondRegistration = await client.PostAsJsonAsync("/api/auth/register",
            new { name = "Second Synthetic User", email = secondEmail, password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.Created, secondRegistration.StatusCode);
        AssertNoStore(secondRegistration);

        using var duplicate = await client.PostAsJsonAsync("/api/auth/register", new { name = "Other", email = $" {email.ToUpperInvariant()} ", password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.Conflict, duplicate.StatusCode);
        var duplicateBody = await duplicate.Content.ReadAsStringAsync();
        Assert.False(duplicateBody.Contains(email, StringComparison.OrdinalIgnoreCase));
        Assert.False(duplicateBody.Contains("Synthetic-password-938!", StringComparison.Ordinal));
        var logText = logs.RenderedMessages;
        Assert.False(logText.Contains(email, StringComparison.OrdinalIgnoreCase));
        Assert.False(logText.Contains("Synthetic-password-938!", StringComparison.Ordinal));

        using var unknownLogin = await client.PostAsJsonAsync("/api/auth/login",
            new { email = $"unknown-{suffix}@example.test", password = "Synthetic-password-938!" });
        using var wrongPasswordLogin = await client.PostAsJsonAsync("/api/auth/login",
            new { email, password = "Definitely-wrong-password-42!" });
        Assert.Equal(HttpStatusCode.Unauthorized, unknownLogin.StatusCode);
        Assert.Equal(HttpStatusCode.Unauthorized, wrongPasswordLogin.StatusCode);
        AssertNoStore(unknownLogin);
        AssertNoStore(wrongPasswordLogin);
        Assert.Equal(await unknownLogin.Content.ReadAsStringAsync(),
            await wrongPasswordLogin.Content.ReadAsStringAsync());

        using var login = await client.PostAsJsonAsync("/api/auth/login", new { email, password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.OK, login.StatusCode);
        using var tokens = JsonDocument.Parse(await login.Content.ReadAsStringAsync());
        var access = tokens.RootElement.GetProperty("accessToken").GetString()!;
        var refreshToken = tokens.RootElement.GetProperty("refreshToken").GetString()!;
        AssertNoStore(login);
        Assert.False(login.Headers.Contains("Set-Cookie"));
        AssertJwtLifetimeAndAudience(access);

        using var secondLogin = await client.PostAsJsonAsync("/api/auth/login",
            new { email = secondEmail, password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.OK, secondLogin.StatusCode);
        AssertNoStore(secondLogin);
        using var secondTokens = JsonDocument.Parse(await secondLogin.Content.ReadAsStringAsync());
        var secondAccess = secondTokens.RootElement.GetProperty("accessToken").GetString()!;

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", access);
        using var me = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.OK, me.StatusCode);
        AssertNoStore(me);
        using var identity = JsonDocument.Parse(await me.Content.ReadAsStringAsync());
        Assert.Equal(new[] { "email", "id", "name" },
            identity.RootElement.EnumerateObject().Select(x => x.Name).OrderBy(name => name, StringComparer.Ordinal).ToArray());
        Assert.DoesNotContain("password", identity.RootElement.ToString(), StringComparison.OrdinalIgnoreCase);
        Assert.DoesNotContain("token", identity.RootElement.ToString(), StringComparison.OrdinalIgnoreCase);

        var invalidAccessTokens = new[]
        {
            CreateSyntheticAccessToken(access, signingKey: Convert.ToBase64String(Enumerable.Repeat((byte)0x5a, 32).ToArray())),
            CreateSyntheticAccessToken(access, issuer: "wrong-issuer"),
            CreateSyntheticAccessToken(access, audience: "wrong-audience"),
            CreateSyntheticAccessToken(access, expires: DateTime.UtcNow.AddMinutes(-10))
        };
        var syntheticPositiveControl = CreateSyntheticAccessToken(access);
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", syntheticPositiveControl);
        using (var acceptedSynthetic = await client.GetAsync("/api/auth/me"))
        {
            Assert.Equal(HttpStatusCode.OK, acceptedSynthetic.StatusCode);
            AssertNoStore(acceptedSynthetic);
        }

        foreach (var invalidAccessToken in invalidAccessTokens)
        {
            client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", invalidAccessToken);
            using var rejected = await client.GetAsync("/api/auth/me");
            Assert.Equal(HttpStatusCode.Unauthorized, rejected.StatusCode);
            AssertNoStore(rejected);
        }

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", access);
        using var stillValid = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.OK, stillValid.StatusCode);
        AssertNoStore(stillValid);

        var mismatchedSubjectToken = CreateSyntheticAccessToken(access, subject: GetTokenClaim(secondAccess, "sub"));
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", mismatchedSubjectToken);
        using (var mismatchedSubject = await client.GetAsync("/api/auth/me"))
        {
            Assert.Equal(HttpStatusCode.Unauthorized, mismatchedSubject.StatusCode);
            AssertNoStore(mismatchedSubject);
        }

        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", access);
        using var logout = await client.PostAsync("/api/auth/logout", null);
        Assert.Equal(HttpStatusCode.NoContent, logout.StatusCode);
        AssertNoStore(logout);
        using var revoked = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.Unauthorized, revoked.StatusCode);
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", secondAccess);
        using var secondStillValid = await client.GetAsync("/api/auth/me");
        Assert.Equal(HttpStatusCode.OK, secondStillValid.StatusCode);
        AssertNoStore(secondStillValid);
        client.DefaultRequestHeaders.Authorization = null;

        using var rotate = await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken });
        Assert.Equal(HttpStatusCode.Unauthorized, rotate.StatusCode);
    }

    [Fact]
    public async Task Concurrent_normalized_registration_and_refresh_rotation_are_single_use()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var suffix = Guid.NewGuid().ToString("N");
        var email = $"race-{suffix}@example.test";
        var registrationAttempts = await Task.WhenAll(
            RegisterAsync(factory, email, "Synthetic-password-938!"),
            RegisterAsync(factory, $" {email.ToUpperInvariant()} ", "Synthetic-password-938!"));

        Assert.Single(registrationAttempts, response => response.StatusCode == HttpStatusCode.Created);
        Assert.Single(registrationAttempts, response => response.StatusCode == HttpStatusCode.Conflict);
        var registration = registrationAttempts.Single(response => response.StatusCode == HttpStatusCode.Created);
        using (registration)
        using (var registrationJson = JsonDocument.Parse(await registration.Content.ReadAsStringAsync()))
        {
            Assert.Equal(new[] { "email", "id", "name" },
                registrationJson.RootElement.EnumerateObject().Select(x => x.Name).OrderBy(name => name, StringComparer.Ordinal).ToArray());
            Assert.DoesNotContain("Synthetic-password-938!", registrationJson.RootElement.ToString(), StringComparison.Ordinal);
        }
        foreach (var response in registrationAttempts.Where(response => response.StatusCode != HttpStatusCode.Created))
            response.Dispose();

        using var client = factory.CreateClient();
        using var login = await client.PostAsJsonAsync("/api/auth/login",
            new { email, password = "Synthetic-password-938!" });
        Assert.Equal(HttpStatusCode.OK, login.StatusCode);
        using var tokenJson = JsonDocument.Parse(await login.Content.ReadAsStringAsync());
        var oldRefresh = tokenJson.RootElement.GetProperty("refreshToken").GetString()!;

        var rotations = await Task.WhenAll(
            RefreshAsync(factory, oldRefresh),
            RefreshAsync(factory, oldRefresh));
        Assert.Single(rotations, response => response.StatusCode == HttpStatusCode.OK);
        Assert.Single(rotations, response => response.StatusCode == HttpStatusCode.Unauthorized);
        var successfulRotation = rotations.Single(response => response.StatusCode == HttpStatusCode.OK);
        using (successfulRotation)
        using (var rotated = JsonDocument.Parse(await successfulRotation.Content.ReadAsStringAsync()))
        {
            Assert.False(string.IsNullOrWhiteSpace(rotated.RootElement.GetProperty("refreshToken").GetString()));
        }
        foreach (var response in rotations.Where(response => response.StatusCode != HttpStatusCode.OK))
            response.Dispose();

        using var replay = await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken = oldRefresh });
        Assert.Equal(HttpStatusCode.Unauthorized, replay.StatusCode);
        using var missing = await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken = "" });
        Assert.Equal(HttpStatusCode.Unauthorized, missing.StatusCode);
    }

    private static async Task<HttpResponseMessage> RegisterAsync(WebApplicationFactory<Program> factory, string email, string password)
    {
        using var client = factory.CreateClient();
        return await client.PostAsJsonAsync("/api/auth/register", new { name = "Synthetic User", email, password });
    }

    private static async Task<HttpResponseMessage> RefreshAsync(WebApplicationFactory<Program> factory, string refreshToken)
    {
        using var client = factory.CreateClient();
        return await client.PostAsJsonAsync("/api/auth/refresh", new { refreshToken });
    }

    private static WebApplicationFactory<Program> CreateFactory(
        bool requireDependencies = false,
        ILoggerProvider? loggerProvider = null,
        bool verbosePostgresErrors = false,
        bool disableAuthRedis = false)
    {
        var database = Environment.GetEnvironmentVariable("MM002_TEST_POSTGRES");
        var redis = Environment.GetEnvironmentVariable("MM002_TEST_REDIS");
        var authRedis = Environment.GetEnvironmentVariable("MM002_TEST_AUTH_REDIS");
        if (requireDependencies && (string.IsNullOrWhiteSpace(database) || string.IsNullOrWhiteSpace(authRedis)))
            throw new InvalidOperationException("Set MM002_TEST_POSTGRES and MM002_TEST_AUTH_REDIS to dedicated disposable PostgreSQL and auth Redis resources.");

        var databaseForTest = database;
        if (verbosePostgresErrors && !string.IsNullOrWhiteSpace(databaseForTest))
        {
            var postgresOptions = new NpgsqlConnectionStringBuilder(databaseForTest)
            {
                IncludeErrorDetail = true,
                LogParameters = true
            };
            databaseForTest = postgresOptions.ConnectionString;
        }

        return new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            if (loggerProvider is not null)
                builder.ConfigureLogging(logging => logging.AddProvider(loggerProvider));
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = SigningKey,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = databaseForTest,
                ["Redis:ConnectionString"] = redis,
                ["AuthRedis:ConnectionString"] = disableAuthRedis ? null : authRedis
            }));
        });
    }

    private sealed class BufferedLoggerProvider : ILoggerProvider
    {
        private readonly ConcurrentQueue<string> _messages = new();
        public string RenderedMessages => string.Join("\n", _messages);
        public ILogger CreateLogger(string categoryName) => new BufferedLogger(_messages, categoryName);
        public void Dispose() { }

        private sealed class BufferedLogger(ConcurrentQueue<string> messages, string category) : ILogger
        {
            public IDisposable? BeginScope<TState>(TState state) where TState : notnull => null;
            public bool IsEnabled(LogLevel logLevel) => true;
            public void Log<TState>(LogLevel logLevel, EventId eventId, TState state, Exception? exception,
                Func<TState, Exception?, string> formatter)
            {
                messages.Enqueue($"{category} {formatter(state, exception)} {exception}");
            }
        }
    }

    private static void AssertNoStore(HttpResponseMessage response)
    {
        var values = response.Headers.TryGetValues("Cache-Control", out var responseValues)
            ? responseValues
            : response.Content.Headers.TryGetValues("Cache-Control", out var contentValues) ? contentValues : [];
        Assert.Contains(values, value => value.Split(',').Any(token =>
            string.Equals(token.Trim(), "no-store", StringComparison.OrdinalIgnoreCase)));
    }

    private static void AssertJwtLifetimeAndAudience(string token)
    {
        var segments = token.Split('.');
        Assert.Equal(3, segments.Length);
        using var payload = JsonDocument.Parse(DecodeBase64Url(segments[1]));
        var root = payload.RootElement;
        Assert.Equal("macromind-tests", root.GetProperty("iss").GetString());
        Assert.Equal("macromind-tests", root.GetProperty("aud").GetString());
        Assert.Equal(900, root.GetProperty("exp").GetInt64() - root.GetProperty("iat").GetInt64());
        Assert.True(root.TryGetProperty("sub", out _));
        Assert.True(root.TryGetProperty("sid", out _));
    }

    private static string CreateSyntheticAccessToken(
        string positiveControlToken,
        string? signingKey = null,
        string? issuer = null,
        string? audience = null,
        DateTime? expires = null,
        string? subject = null)
    {
        var segments = positiveControlToken.Split('.');
        using var payload = JsonDocument.Parse(DecodeBase64Url(segments[1]));
        var claims = new Dictionary<string, object>
        {
            ["sub"] = subject ?? payload.RootElement.GetProperty("sub").GetString()!,
            ["sid"] = payload.RootElement.GetProperty("sid").GetString()!,
            ["jti"] = Guid.NewGuid().ToString("N")
        };
        var key = Convert.FromBase64String(signingKey ?? SigningKey);
        var issuedAt = expires is { } requestedExpiry && requestedExpiry <= DateTime.UtcNow
            ? requestedExpiry.AddMinutes(-20)
            : DateTime.UtcNow;
        return new JsonWebTokenHandler().CreateToken(new SecurityTokenDescriptor
        {
            Issuer = issuer ?? "macromind-tests",
            Audience = audience ?? "macromind-tests",
            IssuedAt = issuedAt,
            NotBefore = issuedAt,
            Expires = expires ?? issuedAt.AddMinutes(15),
            Claims = claims,
            SigningCredentials = new SigningCredentials(
                new SymmetricSecurityKey(key), SecurityAlgorithms.HmacSha256)
        });
    }

    private static string GetTokenClaim(string token, string claim)
    {
        var segments = token.Split('.');
        using var payload = JsonDocument.Parse(DecodeBase64Url(segments[1]));
        return payload.RootElement.GetProperty(claim).GetString()!;
    }

    private static byte[] DecodeBase64Url(string value)
    {
        value = value.Replace('-', '+').Replace('_', '/');
        value = value.PadRight(value.Length + (4 - value.Length % 4) % 4, '=');
        return Convert.FromBase64String(value);
    }
}
