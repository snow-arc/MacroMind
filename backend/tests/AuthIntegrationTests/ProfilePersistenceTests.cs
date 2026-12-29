using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Npgsql;
using Xunit;

namespace MacroMind.AuthIntegrationTests;

public sealed class ProfilePersistenceTests
{
    private const string Origin = "https://app.example.test";
    private const string SigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";

    [Fact]
    public async Task Owner_profile_survives_new_host_and_has_no_identity_or_numeric_target()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var suffix = Guid.NewGuid().ToString("N");
        var email = $"profile-{suffix}@example.test";
        const string password = "Synthetic-password-938!";
        using var registration = await factory.CreateClient().PostAsJsonAsync(
            "/api/auth/register", new { name = "Synthetic Profile User", email, password });
        Assert.Equal(HttpStatusCode.Created, registration.StatusCode);

        using var login = await factory.CreateClient().PostAsJsonAsync(
            "/api/auth/login", new { email, password });
        Assert.Equal(HttpStatusCode.OK, login.StatusCode);
        using var loginJson = JsonDocument.Parse(await login.Content.ReadAsStringAsync());
        var token = loginJson.RootElement.GetProperty("accessToken").GetString()!;

        var profile = new
        {
            timeZone = "America/Los_Angeles",
            ageYears = 34,
            heightCm = 172.25m,
            weightKg = 68.40m,
            biologicalSex = "female",
            goalPreference = "maintain",
            leanMassKg = (decimal?)null
        };
        using (var client = AuthenticatedClient(factory, token))
        using (var put = await client.PutAsJsonAsync("/api/profile", profile))
        {
            Assert.Equal(HttpStatusCode.OK, put.StatusCode);
            AssertNoStore(put);
            using var json = JsonDocument.Parse(await put.Content.ReadAsStringAsync());
            AssertProfileContract(json.RootElement, profile.timeZone);
        }

        // A separate factory forces a new host and persistence context while retaining only
        // the synthetic bearer session and dedicated external fixtures.
        using var freshFactory = CreateFactory(requireDependencies: true);
        using var freshClient = AuthenticatedClient(freshFactory, token);
        using var get = await freshClient.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.OK, get.StatusCode);
        AssertNoStore(get);
        using var persisted = JsonDocument.Parse(await get.Content.ReadAsStringAsync());
        Assert.Equal(34, persisted.RootElement.GetProperty("ageYears").GetInt32());
        Assert.Equal(172.25m, persisted.RootElement.GetProperty("heightCm").GetDecimal());
        Assert.Equal(68.40m, persisted.RootElement.GetProperty("weightKg").GetDecimal());
        Assert.Equal(JsonValueKind.Null, persisted.RootElement.GetProperty("leanMassKg").ValueKind);
        AssertProfileContract(persisted.RootElement, profile.timeZone);
    }

    [Fact]
    public async Task Two_users_are_isolated_and_forged_owner_or_identifier_inputs_are_rejected()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var ownerToken = await RegisterAndLoginAsync(factory, "owner");
        var otherToken = await RegisterAndLoginAsync(factory, "other");
        using var owner = AuthenticatedClient(factory, ownerToken);
        using var other = AuthenticatedClient(factory, otherToken);
        using var created = await owner.PutAsJsonAsync("/api/profile", Profile(weight: 72m));
        Assert.Equal(HttpStatusCode.OK, created.StatusCode);

        using var ownerRead = await owner.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.OK, ownerRead.StatusCode);
        var ownerBefore = await ownerRead.Content.ReadAsStringAsync();
        using var ownerJson = JsonDocument.Parse(ownerBefore);
        var ownerEffectiveDate = ReadDate(ownerJson.RootElement, "effectiveDate");
        using var ownerAsOf = await owner.GetAsync(
            $"/api/profile?asOf={ownerEffectiveDate:yyyy-MM-dd}");
        Assert.Equal(HttpStatusCode.OK, ownerAsOf.StatusCode);
        using var ownerAsOfJson = JsonDocument.Parse(await ownerAsOf.Content.ReadAsStringAsync());
        Assert.Equal(72m, ownerAsOfJson.RootElement.GetProperty("weightKg").GetDecimal());
        using var otherRead = await other.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.NotFound, otherRead.StatusCode);
        using var otherAsOfBeforeWrite = await other.GetAsync(
            $"/api/profile?asOf={ownerEffectiveDate:yyyy-MM-dd}");
        Assert.Equal(HttpStatusCode.NotFound, otherAsOfBeforeWrite.StatusCode);
        AssertNoStore(otherAsOfBeforeWrite);

        using var crossQuery = await other.GetAsync($"/api/profile?userId={Uri.EscapeDataString(SubjectFromToken(ownerToken))}");
        Assert.Equal(HttpStatusCode.BadRequest, crossQuery.StatusCode);
        using var forgedOwnerBody = new HttpRequestMessage(HttpMethod.Put, "/api/profile")
        {
            Content = JsonContent.Create(new
            {
                timeZone = "UTC", ageYears = 31, heightCm = 170m, weightKg = 60m,
                biologicalSex = "male", goalPreference = "maintain", leanMassKg = (decimal?)null,
                userId = SubjectFromToken(ownerToken)
            })
        };
        using var forged = await other.SendAsync(forgedOwnerBody);
        Assert.Equal(HttpStatusCode.BadRequest, forged.StatusCode);
        AssertNoStore(forged);
        using var forgedId = await other.GetAsync($"/api/profile/{SubjectFromToken(ownerToken)}");
        Assert.Equal(HttpStatusCode.NotFound, forgedId.StatusCode);
        using var otherStillAbsent = await other.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.NotFound, otherStillAbsent.StatusCode);

        using var otherCreated = await other.PutAsJsonAsync("/api/profile", Profile(weight: 61m, leanMass: 39m));
        Assert.Equal(HttpStatusCode.OK, otherCreated.StatusCode);
        using var otherCreatedJson = JsonDocument.Parse(await otherCreated.Content.ReadAsStringAsync());
        var otherEffectiveDate = ReadDate(otherCreatedJson.RootElement, "effectiveDate");
        using var otherAsOfAfterWrite = await other.GetAsync(
            $"/api/profile?asOf={otherEffectiveDate:yyyy-MM-dd}");
        Assert.Equal(HttpStatusCode.OK, otherAsOfAfterWrite.StatusCode);
        using var otherAsOfJson = JsonDocument.Parse(await otherAsOfAfterWrite.Content.ReadAsStringAsync());
        Assert.Equal(61m, otherAsOfJson.RootElement.GetProperty("weightKg").GetDecimal());
        Assert.Equal(39m, otherAsOfJson.RootElement.GetProperty("leanMassKg").GetDecimal());
        var otherBeforeHostile = await otherAsOfAfterWrite.Content.ReadAsStringAsync();

        using var hostile = new HttpRequestMessage(HttpMethod.Put, "/api/profile")
        {
            Content = JsonContent.Create(Profile(weight: 61m))
        };
        hostile.Headers.Add("Origin", "https://hostile.example.test");
        other.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", otherToken);
        using var hostileResponse = await other.SendAsync(hostile);
        Assert.Equal(HttpStatusCode.Forbidden, hostileResponse.StatusCode);
        AssertNoStore(hostileResponse);
        using var ownerAfterOtherWritesAndRejectedRequests = await owner.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.OK, ownerAfterOtherWritesAndRejectedRequests.StatusCode);
        using var ownerAfterJson = JsonDocument.Parse(
            await ownerAfterOtherWritesAndRejectedRequests.Content.ReadAsStringAsync());
        Assert.True(JsonElement.DeepEquals(ownerJson.RootElement, ownerAfterJson.RootElement));
        using var otherAfterHostileWrite = await other.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.OK, otherAfterHostileWrite.StatusCode);
        using var otherBeforeJson = JsonDocument.Parse(otherBeforeHostile);
        using var otherAfterJson = JsonDocument.Parse(await otherAfterHostileWrite.Content.ReadAsStringAsync());
        Assert.True(JsonElement.DeepEquals(otherBeforeJson.RootElement, otherAfterJson.RootElement));
    }

    [Fact]
    public async Task Authenticated_profile_rejects_invalid_values_shape_duplicate_and_forged_query()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var token = await RegisterAndLoginAsync(factory, "validation");
        using var client = AuthenticatedClient(factory, token);

        using (var wrongContentType = new HttpRequestMessage(HttpMethod.Put, "/api/profile")
        {
            Content = new StringContent("{}", System.Text.Encoding.UTF8, "text/plain")
        })
        using (var response = await client.SendAsync(wrongContentType))
        {
            Assert.Equal(HttpStatusCode.UnsupportedMediaType, response.StatusCode);
            AssertNoStore(response);
        }

        string[] invalidBodies =
        [
            "{",
            """{"timeZone":"UTC","ageYears":0,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":300.01,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":170.001,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"Not/A_Zone","ageYears":30,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":170,"weightKg":70,"biologicalSex":"unknown","goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":70.01}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null,"userId":"forged"}""",
            """{"timeZone":"UTC","ageYears":30,"ageYears":31,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""",
            """{"timeZone":"UTC","ageYears":30,"heightCm":170.001e0,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}"""
        ];
        foreach (var body in invalidBodies)
        {
            using var response = await client.PutAsync("/api/profile",
                new StringContent(body, System.Text.Encoding.UTF8, "application/json"));
            Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
            AssertNoStore(response);
        }

        var exactLimitBody = """{"timeZone":"UTC","ageYears":30,"heightCm":170,"weightKg":70,"biologicalSex":null,"goalPreference":"maintain","leanMassKg":null}""";
        exactLimitBody += new string(' ', 4096 - System.Text.Encoding.UTF8.GetByteCount(exactLimitBody));
        Assert.Equal(4096, System.Text.Encoding.UTF8.GetByteCount(exactLimitBody));
        using (var exactLimit = await client.PutAsync("/api/profile",
                   new StringContent(exactLimitBody, System.Text.Encoding.UTF8, "application/json")))
        {
            Assert.Equal(HttpStatusCode.OK, exactLimit.StatusCode);
            AssertNoStore(exactLimit);
        }
        using var oversized = await client.PutAsync("/api/profile",
            new StringContent(exactLimitBody + " ", System.Text.Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.BadRequest, oversized.StatusCode);
        AssertNoStore(oversized);
        using var afterRejectedWrite = await client.GetAsync("/api/profile");
        Assert.Equal(HttpStatusCode.OK, afterRejectedWrite.StatusCode);
        AssertNoStore(afterRejectedWrite);
        using var afterRejectedJson = JsonDocument.Parse(await afterRejectedWrite.Content.ReadAsStringAsync());
        Assert.Equal(70m, afterRejectedJson.RootElement.GetProperty("weightKg").GetDecimal());

        using var forgedQuery = await client.GetAsync("/api/profile?ownerId=forged");
        Assert.Equal(HttpStatusCode.BadRequest, forgedQuery.StatusCode);
        AssertNoStore(forgedQuery);
        using var forgedPutQuery = await client.PutAsJsonAsync("/api/profile?userId=forged", Profile());
        Assert.Equal(HttpStatusCode.BadRequest, forgedPutQuery.StatusCode);
        AssertNoStore(forgedPutQuery);
        using var repeatedAsOf = await client.GetAsync(
            "/api/profile?asOf=2027-01-01&asOf=2027-01-02");
        Assert.Equal(HttpStatusCode.BadRequest, repeatedAsOf.StatusCode);
        AssertNoStore(repeatedAsOf);
        using var nonStrictAsOf = await client.GetAsync("/api/profile?asOf=2027-1-01");
        Assert.Equal(HttpStatusCode.BadRequest, nonStrictAsOf.StatusCode);
        AssertNoStore(nonStrictAsOf);
    }

    [Fact]
    public async Task Injected_clock_controls_midnight_history_idempotence_rollback_and_null_preservation()
    {
        var clock = new MutableTimeProvider(new DateTimeOffset(2027, 1, 2, 7, 59, 0, TimeSpan.Zero));
        using var factory = CreateFactory(requireDependencies: true, clock);
        var token = await RegisterAndLoginAsync(factory, "clock");
        using var client = AuthenticatedClient(factory, token);

        var firstProfile = Profile("America/Los_Angeles", weight: 68m, leanMass: null);
        using var firstPut = await client.PutAsJsonAsync("/api/profile", firstProfile);
        Assert.Equal(HttpStatusCode.OK, firstPut.StatusCode);
        using var first = JsonDocument.Parse(await firstPut.Content.ReadAsStringAsync());
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(first.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(first.RootElement, "effectiveDate"));
        var firstRecorded = first.RootElement.GetProperty("recordedAtUtc").GetDateTime();

        clock.SetUtcNow(new DateTimeOffset(2027, 1, 2, 8, 1, 0, TimeSpan.Zero));
        using var identicalPut = await client.PutAsJsonAsync("/api/profile", firstProfile);
        Assert.Equal(HttpStatusCode.OK, identicalPut.StatusCode);
        using var identical = JsonDocument.Parse(await identicalPut.Content.ReadAsStringAsync());
        Assert.Equal(firstRecorded, identical.RootElement.GetProperty("recordedAtUtc").GetDateTime());
        Assert.Equal(ReadDate(first.RootElement, "localDate"), ReadDate(identical.RootElement, "localDate"));
        Assert.Equal(ReadDate(first.RootElement, "effectiveDate"), ReadDate(identical.RootElement, "effectiveDate"));

        using var secondPut = await client.PutAsJsonAsync("/api/profile",
            Profile("America/Los_Angeles", weight: 67m, leanMass: 40m));
        Assert.Equal(HttpStatusCode.OK, secondPut.StatusCode);
        using var second = JsonDocument.Parse(await secondPut.Content.ReadAsStringAsync());
        Assert.Equal(new DateOnly(2027, 1, 2), ReadDate(second.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 2), ReadDate(second.RootElement, "effectiveDate"));
        Assert.Equal(40m, second.RootElement.GetProperty("leanMassKg").GetDecimal());

        using var historical = await client.GetAsync("/api/profile?asOf=2027-01-01");
        Assert.Equal(HttpStatusCode.OK, historical.StatusCode);
        AssertNoStore(historical);
        using var historicalJson = JsonDocument.Parse(await historical.Content.ReadAsStringAsync());
        Assert.Equal(68m, historicalJson.RootElement.GetProperty("weightKg").GetDecimal());
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(historicalJson.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(historicalJson.RootElement, "effectiveDate"));
        Assert.Equal(JsonValueKind.Null, historicalJson.RootElement.GetProperty("leanMassKg").ValueKind);
        AssertTargetUnavailable(historicalJson.RootElement);

        clock.SetUtcNow(new DateTimeOffset(2027, 1, 2, 7, 0, 0, TimeSpan.Zero));
        using var rollbackPut = await client.PutAsJsonAsync("/api/profile",
            Profile("America/Los_Angeles", weight: 66m, leanMass: null));
        Assert.Equal(HttpStatusCode.OK, rollbackPut.StatusCode);
        using var rollback = JsonDocument.Parse(await rollbackPut.Content.ReadAsStringAsync());
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(rollback.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 2), ReadDate(rollback.RootElement, "effectiveDate"));
        Assert.Equal(JsonValueKind.Null, rollback.RootElement.GetProperty("leanMassKg").ValueKind);
        using var latestAtJan2 = await client.GetAsync("/api/profile?asOf=2027-01-02");
        Assert.Equal(HttpStatusCode.OK, latestAtJan2.StatusCode);
        using var latestJson = JsonDocument.Parse(await latestAtJan2.Content.ReadAsStringAsync());
        Assert.Equal(66m, latestJson.RootElement.GetProperty("weightKg").GetDecimal());
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(latestJson.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 2), ReadDate(latestJson.RootElement, "effectiveDate"));
        AssertTargetUnavailable(latestJson.RootElement);
        using var stillHistorical = await client.GetAsync("/api/profile?asOf=2027-01-01");
        Assert.Equal(HttpStatusCode.OK, stillHistorical.StatusCode);
        using var stillHistoricalJson = JsonDocument.Parse(await stillHistorical.Content.ReadAsStringAsync());
        Assert.Equal(68m, stillHistoricalJson.RootElement.GetProperty("weightKg").GetDecimal());
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(stillHistoricalJson.RootElement, "localDate"));
        Assert.Equal(new DateOnly(2027, 1, 1), ReadDate(stillHistoricalJson.RootElement, "effectiveDate"));
        AssertTargetUnavailable(stillHistoricalJson.RootElement);
    }

    [Fact]
    public async Task Concurrent_first_profile_writes_preserve_both_revisions_and_owner_foreign_key()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var token = await RegisterAndLoginAsync(factory, "concurrent-first-write");
        var ownerId = Guid.Parse(SubjectFromToken(token));
        using var firstClient = AuthenticatedClient(factory, token);
        using var secondClient = AuthenticatedClient(factory, token);

        var responses = await Task.WhenAll(
            firstClient.PutAsJsonAsync("/api/profile", new
            {
                timeZone = "UTC", ageYears = 32, heightCm = 170m, weightKg = 64m,
                biologicalSex = "female", goalPreference = "maintain", leanMassKg = (decimal?)null
            }),
            secondClient.PutAsJsonAsync("/api/profile", new
            {
                timeZone = "UTC", ageYears = 33, heightCm = 181m, weightKg = 82m,
                biologicalSex = "male", goalPreference = "gain", leanMassKg = 61m
            }));
        foreach (var response in responses)
        {
            using (response)
                Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        }

        await using var connection = new NpgsqlConnection(
            Environment.GetEnvironmentVariable("MM002_TEST_POSTGRES")!);
        await connection.OpenAsync();
        await using (var command = new NpgsqlCommand(
            """SELECT "Revision", "HeightCm", "WeightKg" FROM "ProfileRevisions" WHERE "OwnerId" = @owner ORDER BY "Revision" """,
            connection))
        {
            command.Parameters.AddWithValue("owner", ownerId);
            await using var reader = await command.ExecuteReaderAsync();
            var revisions = new List<(long Revision, decimal Height, decimal Weight)>();
            while (await reader.ReadAsync())
                revisions.Add((reader.GetInt64(0), reader.GetDecimal(1), reader.GetDecimal(2)));
            Assert.Equal(2, revisions.Count);
            Assert.Equal(new long[] { 1, 2 }, revisions.Select(row => row.Revision).ToArray());
            Assert.Equal(new[] { (170m, 64m), (181m, 82m) },
                revisions.Select(row => (row.Height, row.Weight)).OrderBy(row => row.Height).ToArray());
        }

        await using var foreignKeyCommand = new NpgsqlCommand(
            """
            SELECT count(*) FROM pg_constraint
            WHERE conname = 'FK_ProfileRevisions_Users_OwnerId'
              AND conrelid = '"ProfileRevisions"'::regclass
              AND confrelid = '"Users"'::regclass
            """, connection);
        Assert.Equal(1L, (long)(await foreignKeyCommand.ExecuteScalarAsync())!);
    }

    private static void AssertProfileContract(JsonElement root, string timeZone)
    {
        Assert.Equal(timeZone, root.GetProperty("timeZone").GetString());
        Assert.False(root.TryGetProperty("userId", out _));
        Assert.False(root.TryGetProperty("ownerId", out _));
        var target = root.GetProperty("target");
        Assert.Equal("unavailable", target.GetProperty("status").GetString());
        Assert.Equal("policyNotApproved", target.GetProperty("reason").GetString());
        Assert.Equal(JsonValueKind.Null, target.GetProperty("kcal").ValueKind);
    }

    private static void AssertTargetUnavailable(JsonElement root)
    {
        var target = root.GetProperty("target");
        Assert.Equal("unavailable", target.GetProperty("status").GetString());
        Assert.Equal("policyNotApproved", target.GetProperty("reason").GetString());
        Assert.Equal(JsonValueKind.Null, target.GetProperty("kcal").ValueKind);
    }

    private static HttpClient AuthenticatedClient(WebApplicationFactory<Program> factory, string token)
    {
        var client = factory.CreateClient();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
        return client;
    }

    private static WebApplicationFactory<Program> CreateFactory(bool requireDependencies, MutableTimeProvider? clock = null)
    {
        var database = Environment.GetEnvironmentVariable("MM002_TEST_POSTGRES");
        var redis = Environment.GetEnvironmentVariable("MM002_TEST_REDIS");
        var authRedis = Environment.GetEnvironmentVariable("MM002_TEST_AUTH_REDIS");
        if (requireDependencies && (string.IsNullOrWhiteSpace(database) ||
            string.IsNullOrWhiteSpace(redis) || string.IsNullOrWhiteSpace(authRedis)))
            throw new InvalidOperationException(
                "Set MM002_TEST_POSTGRES, MM002_TEST_REDIS, and MM002_TEST_AUTH_REDIS to dedicated disposable PostgreSQL and Redis resources.");

        return new WebApplicationFactory<Program>().WithWebHostBuilder(builder =>
        {
            builder.UseEnvironment("Production");
            builder.ConfigureAppConfiguration((_, config) => config.AddInMemoryCollection(new Dictionary<string, string?>
            {
                ["Auth:SigningKeyBase64"] = SigningKey,
                ["Auth:Issuer"] = "macromind-tests",
                ["Auth:Audience"] = "macromind-tests",
                ["Auth:AllowedOrigins:0"] = Origin,
                ["ConnectionStrings:MacroMind"] = database,
                ["Redis:ConnectionString"] = redis,
                ["AuthRedis:ConnectionString"] = authRedis
            }));
            if (clock is not null)
                builder.ConfigureTestServices(services =>
                {
                    services.RemoveAll<TimeProvider>();
                    services.AddSingleton<TimeProvider>(clock);
                });
        });
    }

    private static async Task<string> RegisterAndLoginAsync(WebApplicationFactory<Program> factory, string label)
    {
        var email = $"profile-{label}-{Guid.NewGuid():N}@example.test";
        const string password = "Synthetic-password-938!";
        using (var registration = await factory.CreateClient().PostAsJsonAsync(
                   "/api/auth/register", new { name = "Synthetic User", email, password }))
            Assert.Equal(HttpStatusCode.Created, registration.StatusCode);
        using var login = await factory.CreateClient().PostAsJsonAsync("/api/auth/login", new { email, password });
        Assert.Equal(HttpStatusCode.OK, login.StatusCode);
        using var json = JsonDocument.Parse(await login.Content.ReadAsStringAsync());
        return json.RootElement.GetProperty("accessToken").GetString()!;
    }

    private static object Profile(string timeZone = "UTC", decimal weight = 70m, decimal? leanMass = null) => new
    {
        timeZone, ageYears = 34, heightCm = 172.25m, weightKg = weight,
        biologicalSex = "female", goalPreference = "maintain", leanMassKg = leanMass
    };

    private static string SubjectFromToken(string token)
    {
        var parts = token.Split('.');
        var payload = parts[1].Replace('-', '+').Replace('_', '/');
        payload = payload.PadRight(payload.Length + (4 - payload.Length % 4) % 4, '=');
        using var json = JsonDocument.Parse(Convert.FromBase64String(payload));
        return json.RootElement.GetProperty("sub").GetString()!;
    }

    private static DateOnly ReadDate(JsonElement root, string name) =>
        DateOnly.ParseExact(root.GetProperty(name).GetString()!, "yyyy-MM-dd",
            System.Globalization.CultureInfo.InvariantCulture);

    private sealed class MutableTimeProvider(DateTimeOffset initial) : TimeProvider
    {
        private DateTimeOffset _now = initial;
        public override DateTimeOffset GetUtcNow() => _now;
        public void SetUtcNow(DateTimeOffset value) => _now = value;
    }

    private static void AssertNoStore(HttpResponseMessage response)
    {
        var values = response.Headers.TryGetValues("Cache-Control", out var headers)
            ? headers
            : response.Content.Headers.TryGetValues("Cache-Control", out var content) ? content : [];
        Assert.Contains(values, value => value.Split(',').Any(part =>
            string.Equals(part.Trim(), "no-store", StringComparison.OrdinalIgnoreCase)));
    }
}
