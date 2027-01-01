using System.Net;
using System.Net.Http.Headers;
using System.Net.Http.Json;
using System.Runtime.ExceptionServices;
using System.Text;
using System.Text.Json;
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.Extensions.Configuration;
using Npgsql;
using Xunit;

namespace MacroMind.AuthIntegrationTests;

public sealed class FoodCatalogContractTests
{
    private const string SigningKey = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8=";
    private const string Origin = "https://app.example.test";

    [Fact]
    public async Task Foods_preflight_is_anonymous_but_regular_requests_require_bearer()
    {
        using var factory = CreateFactory(requireDependencies: false);
        using var client = factory.CreateClient();

        using var preflight = new HttpRequestMessage(HttpMethod.Options, "/api/foods");
        preflight.Headers.Add("Origin", Origin);
        preflight.Headers.Add("Access-Control-Request-Method", "GET");
        using var options = await client.SendAsync(preflight);
        Assert.Equal(HttpStatusCode.NoContent, options.StatusCode);
        Assert.Equal(Origin, options.Headers.GetValues("Access-Control-Allow-Origin").Single());
        AssertNoStore(options);

        using var anonymous = await client.GetAsync("/api/foods");
        Assert.Equal(HttpStatusCode.Unauthorized, anonymous.StatusCode);
        AssertNoStore(anonymous);

        foreach (var path in new[] { $"/api/foods/{Guid.NewGuid():D}", "/api/foods/barcode/036000291452" })
        {
            using var denied = await client.GetAsync(path);
            Assert.Equal(HttpStatusCode.Unauthorized, denied.StatusCode);
            AssertNoStore(denied);
        }
        using (var deniedPut = await client.PutAsJsonAsync($"/api/foods/custom/{Guid.NewGuid():D}", FoodWrite("anonymous")))
        {
            Assert.Equal(HttpStatusCode.Unauthorized, deniedPut.StatusCode);
            AssertNoStore(deniedPut);
        }
        using (var deniedDelete = await client.DeleteAsync($"/api/foods/custom/{Guid.NewGuid():D}"))
        {
            Assert.Equal(HttpStatusCode.Unauthorized, deniedDelete.StatusCode);
            AssertNoStore(deniedDelete);
        }

        foreach (var method in new[] { "PUT", "DELETE" })
        {
            using var browserPreflight = new HttpRequestMessage(HttpMethod.Options, "/api/foods/custom/" + Guid.NewGuid().ToString("D"));
            browserPreflight.Headers.Add("Origin", Origin);
            browserPreflight.Headers.Add("Access-Control-Request-Method", method);
            browserPreflight.Headers.Add("Access-Control-Request-Headers", "authorization,content-type");
            using var response = await client.SendAsync(browserPreflight);
            Assert.Equal(HttpStatusCode.NoContent, response.StatusCode);
            Assert.Equal(Origin, response.Headers.GetValues("Access-Control-Allow-Origin").Single());
            Assert.Contains(method, response.Headers.GetValues("Access-Control-Allow-Methods")
                .SelectMany(value => value.Split(',')).Select(value => value.Trim()), StringComparer.OrdinalIgnoreCase);
            var allowedHeaders = string.Join(",", response.Headers.GetValues("Access-Control-Allow-Headers"));
            Assert.Contains("authorization", allowedHeaders, StringComparison.OrdinalIgnoreCase);
            Assert.Contains("content-type", allowedHeaders, StringComparison.OrdinalIgnoreCase);
            AssertNoStore(response);
        }
        using (var nearOrigin = new HttpRequestMessage(HttpMethod.Options, "/api/foods"))
        {
            nearOrigin.Headers.Add("Origin", "https://app.example.test.evil");
            nearOrigin.Headers.Add("Access-Control-Request-Method", "GET");
            using var denied = await client.SendAsync(nearOrigin);
            Assert.Equal(HttpStatusCode.Forbidden, denied.StatusCode);
            Assert.False(denied.Headers.Contains("Access-Control-Allow-Origin"));
            AssertNoStore(denied);
        }
        using (var plainOptions = await client.SendAsync(new HttpRequestMessage(HttpMethod.Options, "/api/foods")))
        {
            Assert.Equal(HttpStatusCode.Unauthorized, plainOptions.StatusCode);
            AssertNoStore(plainOptions);
        }
        using var health = await client.GetAsync("/api/health");
        Assert.Equal(HttpStatusCode.OK, health.StatusCode);
        Assert.False(HasNoStore(health));
    }

    [Fact]
    public async Task Custom_foods_are_owner_scoped_validated_and_gtin_is_canonical()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var (ownerToken, ownerId) = await RegisterAndLoginAsync(factory, "owner");
        var (otherToken, otherOwnerId) = await RegisterAndLoginAsync(factory, "other");
        using var owner = AuthenticatedClient(factory, ownerToken);
        using var other = AuthenticatedClient(factory, otherToken);
        using var otherSeed = await other.PostAsJsonAsync("/api/foods/custom", FoodWrite("Other-owned seed"));
        Assert.Equal(HttpStatusCode.Created, otherSeed.StatusCode);
        using var otherSeedJson = JsonDocument.Parse(await otherSeed.Content.ReadAsStringAsync());
        var otherFoodId = otherSeedJson.RootElement.GetProperty("id").GetGuid();

        using var create = await owner.PostAsync("/api/foods/custom", new StringContent(
            """{"name":"Owner cereal","gtin":"036000291452","per100g":{"energyKcal":0,"proteinG":4,"carbohydrateG":12,"fatG":3,"carbohydrateBasis":"total"}}""",
            Encoding.UTF8, "application/json"));
        Assert.Equal(HttpStatusCode.Created, create.StatusCode);
        AssertNoStore(create);
        Assert.NotNull(create.Headers.Location);
        using var created = JsonDocument.Parse(await create.Content.ReadAsStringAsync());
        var foodId = created.RootElement.GetProperty("id").GetGuid();
        Assert.Equal("00036000291452", created.RootElement.GetProperty("gtin").GetString());
        Assert.True(created.RootElement.GetProperty("isCustom").GetBoolean());
        Assert.Equal("manual", created.RootElement.GetProperty("source").GetString());
        Assert.Equal(JsonValueKind.Null, created.RootElement.GetProperty("sourceId").ValueKind);
        var nutrients = created.RootElement.GetProperty("per100g");
        Assert.Equal(0m, nutrients.GetProperty("energyKcal").GetDecimal());
        Assert.Equal(JsonValueKind.Null, nutrients.GetProperty("fiberG").ValueKind);
        Assert.Equal(JsonValueKind.Null, nutrients.GetProperty("sugarsG").ValueKind);
        Assert.Equal(JsonValueKind.Null, nutrients.GetProperty("sodiumMg").ValueKind);
        Assert.Equal("total", nutrients.GetProperty("carbohydrateBasis").GetString());
        Assert.False(created.RootElement.TryGetProperty("ownerId", out _));
        using (var omittedRead = await owner.GetAsync($"/api/foods/{foodId}"))
        {
            Assert.Equal(HttpStatusCode.OK, omittedRead.StatusCode);
            using var omittedJson = JsonDocument.Parse(await omittedRead.Content.ReadAsStringAsync());
            var persistedNutrients = omittedJson.RootElement.GetProperty("per100g");
            Assert.Equal(JsonValueKind.Null, persistedNutrients.GetProperty("fiberG").ValueKind);
            Assert.Equal(JsonValueKind.Null, persistedNutrients.GetProperty("sugarsG").ValueKind);
            Assert.Equal(JsonValueKind.Null, persistedNutrients.GetProperty("sodiumMg").ValueKind);
            Assert.Equal(0m, persistedNutrients.GetProperty("energyKcal").GetDecimal());
        }

        var tieIds = new List<Guid>();
        foreach (var _ in new[] { 1, 2, 3 })
        {
            using var tied = await owner.PostAsJsonAsync("/api/foods/custom",
                FoodWrite("Stable tie seed"));
            Assert.Equal(HttpStatusCode.Created, tied.StatusCode);
            using var tiedJson = JsonDocument.Parse(await tied.Content.ReadAsStringAsync());
            tieIds.Add(tiedJson.RootElement.GetProperty("id").GetGuid());
        }
        foreach (var term in new[] { "Owner cereal", "stable TIE", "وجبة عربية", "mixed عربي" })
        {
            var shouldSeed = term is "وجبة عربية" or "mixed عربي";
            if (shouldSeed)
            {
                using var searchable = await owner.PostAsJsonAsync("/api/foods/custom", FoodWrite(term));
                Assert.Equal(HttpStatusCode.Created, searchable.StatusCode);
            }
            using var search = await owner.GetAsync("/api/foods?q=" + Uri.EscapeDataString(term));
            Assert.Equal(HttpStatusCode.OK, search.StatusCode);
            AssertNoStore(search);
            using var searchJson = JsonDocument.Parse(await search.Content.ReadAsStringAsync());
            Assert.NotEmpty(ReadIds(searchJson.RootElement));
        }
        var exactMatchCases = new[]
        {
            (Query: "mm004 blueberry harvest", TargetName: "MM004 Blueberry bowl", TargetBrand: "Harvest oats",
                DecoyA: ("MM004 Blueberry only", (string?)"Plain oats"), DecoyB: ("MM004 Berry", (string?)"Harvest only")),
            (Query: "mm004 تفاح شوفان", TargetName: "MM004 تفاح", TargetBrand: "شوفان عضوي",
                DecoyA: ("MM004 تفاح فقط", (string?)"ماء"), DecoyB: ("MM004 كمثرى", (string?)"شوفان فقط")),
            (Query: "mm004 berry تمر", TargetName: "MM004 berry bowl", TargetBrand: "تمر طبيعي",
                DecoyA: ("MM004 berry only", (string?)"plain"), DecoyB: ("MM004 date bowl", (string?)"تمر only"))
        };
        foreach (var testCase in exactMatchCases)
        {
            var targetId = await CreateFoodAsync(owner, FoodWrite(testCase.TargetName, brand: testCase.TargetBrand));
            var decoyA = await CreateFoodAsync(owner, FoodWrite(testCase.DecoyA.Item1, brand: testCase.DecoyA.Item2));
            var decoyB = await CreateFoodAsync(owner, FoodWrite(testCase.DecoyB.Item1, brand: testCase.DecoyB.Item2));
            using var exact = await owner.GetAsync("/api/foods?q=" + Uri.EscapeDataString(testCase.Query));
            Assert.Equal(HttpStatusCode.OK, exact.StatusCode);
            AssertNoStore(exact);
            using var exactJson = JsonDocument.Parse(await exact.Content.ReadAsStringAsync());
            Assert.Equal(new[] { targetId }, ReadIds(exactJson.RootElement));
            Assert.DoesNotContain(decoyA, ReadIds(exactJson.RootElement));
            Assert.DoesNotContain(decoyB, ReadIds(exactJson.RootElement));
        }
        using (var firstPage = await owner.GetAsync("/api/foods?q=Stable%20tie&page=1&pageSize=2"))
        using (var secondPage = await owner.GetAsync("/api/foods?q=Stable%20tie&page=2&pageSize=2"))
        {
            Assert.Equal(HttpStatusCode.OK, firstPage.StatusCode);
            Assert.Equal(HttpStatusCode.OK, secondPage.StatusCode);
            using var firstJson = JsonDocument.Parse(await firstPage.Content.ReadAsStringAsync());
            using var secondJson = JsonDocument.Parse(await secondPage.Content.ReadAsStringAsync());
            var firstIds = ReadIds(firstJson.RootElement);
            var secondIds = ReadIds(secondJson.RootElement);
            Assert.Equal(2, firstIds.Length);
            Assert.Single(secondIds);
            Assert.Equal(tieIds.Order().ToArray(), firstIds.Concat(secondIds).Order().ToArray());
            Assert.Equal(tieIds.Order().ToArray(), firstIds.Concat(secondIds).ToArray());
            Assert.True(firstJson.RootElement.GetProperty("hasNext").GetBoolean());
            Assert.False(secondJson.RootElement.GetProperty("hasNext").GetBoolean());
        }

        using var ownBarcode = await owner.GetAsync("/api/foods/barcode/00036000291452");
        Assert.Equal(HttpStatusCode.OK, ownBarcode.StatusCode);
        using var ownBarcodeJson = JsonDocument.Parse(await ownBarcode.Content.ReadAsStringAsync());
        Assert.Equal(foodId, ownBarcodeJson.RootElement.GetProperty("id").GetGuid());
        using var equivalentBarcode = await owner.GetAsync("/api/foods/barcode/036000291452");
        Assert.Equal(HttpStatusCode.OK, equivalentBarcode.StatusCode);
        using var missingBarcode = await owner.GetAsync("/api/foods/barcode/00036000291469");
        Assert.Equal(HttpStatusCode.NotFound, missingBarcode.StatusCode);
        AssertNoStore(missingBarcode);
        using var invalidBarcode = await owner.GetAsync("/api/foods/barcode/036000291453");
        Assert.Equal(HttpStatusCode.BadRequest, invalidBarcode.StatusCode);
        AssertNoStore(invalidBarcode);

        using var otherDetail = await other.GetAsync($"/api/foods/{foodId}");
        Assert.Equal(HttpStatusCode.NotFound, otherDetail.StatusCode);
        AssertNoStore(otherDetail);
        using var otherBarcode = await other.GetAsync("/api/foods/barcode/036000291452");
        Assert.Equal(HttpStatusCode.NotFound, otherBarcode.StatusCode);
        using var otherSearch = await other.GetAsync("/api/foods?q=Owner%20cereal");
        Assert.Equal(HttpStatusCode.OK, otherSearch.StatusCode);
        using var otherSearchJson = JsonDocument.Parse(await otherSearch.Content.ReadAsStringAsync());
        Assert.DoesNotContain(foodId, ReadIds(otherSearchJson.RootElement));
        using var anonymousWrite = await factory.CreateClient().PostAsJsonAsync(
            "/api/foods/custom", FoodWrite("Anonymous food"));
        Assert.Equal(HttpStatusCode.Unauthorized, anonymousWrite.StatusCode);
        AssertNoStore(anonymousWrite);

        using var forgedOwner = await other.PostAsJsonAsync("/api/foods/custom",
            new { name = "Forged owner", per100g = FoodWrite("x").per100g, ownerId });
        Assert.Equal(HttpStatusCode.BadRequest, forgedOwner.StatusCode);
        AssertNoStore(forgedOwner);
        using var forgedProvenance = await other.PostAsJsonAsync("/api/foods/custom",
            new { name = "Forged provenance", per100g = FoodWrite("x").per100g, source = "provider", sourceId = "forged" });
        Assert.Equal(HttpStatusCode.BadRequest, forgedProvenance.StatusCode);
        AssertNoStore(forgedProvenance);
        using var negativeNutrient = await owner.PostAsJsonAsync("/api/foods/custom",
            new { name = "Negative nutrient", per100g = new Nutrients(-0.001m, 1m, 2m, 3m, "total", null, null, null) });
        Assert.Equal(HttpStatusCode.BadRequest, negativeNutrient.StatusCode);
        AssertNoStore(negativeNutrient);
        using var overPrecision = await owner.PostAsJsonAsync("/api/foods/custom",
            new { name = "Precision nutrient", per100g = new Nutrients(10.0001m, 1m, 2m, 3m, "total", null, null, null) });
        Assert.Equal(HttpStatusCode.BadRequest, overPrecision.StatusCode);
        AssertNoStore(overPrecision);
        using var wrongMedia = await owner.PostAsync("/api/foods/custom",
            new StringContent("{}", Encoding.UTF8, "text/plain"));
        Assert.Equal(HttpStatusCode.UnsupportedMediaType, wrongMedia.StatusCode);
        AssertNoStore(wrongMedia);

        using var ownerUpdate = await owner.PutAsJsonAsync($"/api/foods/custom/{foodId}",
            FoodWrite("Owner cereal revised", gtin: "00036000291452", fiber: 0m));
        Assert.Equal(HttpStatusCode.OK, ownerUpdate.StatusCode);
        AssertNoStore(ownerUpdate);
        using var crossUpdate = await other.PutAsJsonAsync($"/api/foods/custom/{foodId}", FoodWrite("Takeover"));
        Assert.Equal(HttpStatusCode.NotFound, crossUpdate.StatusCode);
        using var crossDelete = await other.DeleteAsync($"/api/foods/custom/{foodId}");
        Assert.Equal(HttpStatusCode.NotFound, crossDelete.StatusCode);
        using var ownerRead = await owner.GetAsync($"/api/foods/{foodId}");
        Assert.Equal(HttpStatusCode.OK, ownerRead.StatusCode);
        using var ownerReadJson = JsonDocument.Parse(await ownerRead.Content.ReadAsStringAsync());
        Assert.Equal("Owner cereal revised", ownerReadJson.RootElement.GetProperty("name").GetString());
        Assert.Equal(0m, ownerReadJson.RootElement.GetProperty("per100g").GetProperty("fiberG").GetDecimal());
        Assert.Equal(JsonValueKind.Null, ownerReadJson.RootElement.GetProperty("per100g").GetProperty("sugarsG").ValueKind);
        Assert.Equal(JsonValueKind.Null, ownerReadJson.RootElement.GetProperty("per100g").GetProperty("sodiumMg").ValueKind);

        using var forgedPut = await owner.PutAsJsonAsync($"/api/foods/custom/{foodId}", new
        {
            name = "Forged replacement",
            per100g = FoodWrite("x").per100g,
            ownerId,
            id = otherFoodId,
            source = "provider",
            sourceId = "forged-provenance"
        });
        Assert.Equal(HttpStatusCode.BadRequest, forgedPut.StatusCode);
        AssertNoStore(forgedPut);
        using var forgedOtherOwnerId = await owner.PutAsJsonAsync($"/api/foods/custom/{foodId}", new
        {
            name = "Forged other owner",
            per100g = FoodWrite("x").per100g,
            ownerId = otherOwnerId
        });
        Assert.Equal(HttpStatusCode.BadRequest, forgedOtherOwnerId.StatusCode);
        AssertNoStore(forgedOtherOwnerId);
        using var forgedPutProvenance = await owner.PutAsJsonAsync($"/api/foods/custom/{foodId}", new
        {
            name = "Forged provenance",
            per100g = FoodWrite("x").per100g,
            source = "provider",
            sourceId = "forged"
        });
        Assert.Equal(HttpStatusCode.BadRequest, forgedPutProvenance.StatusCode);
        AssertNoStore(forgedPutProvenance);
        using var unchangedAfterForgedPut = await owner.GetAsync($"/api/foods/{foodId}");
        using var unchangedJson = JsonDocument.Parse(await unchangedAfterForgedPut.Content.ReadAsStringAsync());
        Assert.Equal("Owner cereal revised", unchangedJson.RootElement.GetProperty("name").GetString());
        Assert.Equal(foodId, unchangedJson.RootElement.GetProperty("id").GetGuid());
        Assert.Equal("00036000291452", unchangedJson.RootElement.GetProperty("gtin").GetString());
        Assert.Equal("manual", unchangedJson.RootElement.GetProperty("source").GetString());
        Assert.Equal(JsonValueKind.Null, unchangedJson.RootElement.GetProperty("sourceId").ValueKind);
        var unchangedNutrients = unchangedJson.RootElement.GetProperty("per100g");
        Assert.Equal(100m, unchangedNutrients.GetProperty("energyKcal").GetDecimal());
        Assert.Equal(4m, unchangedNutrients.GetProperty("proteinG").GetDecimal());
        Assert.Equal(12m, unchangedNutrients.GetProperty("carbohydrateG").GetDecimal());
        Assert.Equal(3m, unchangedNutrients.GetProperty("fatG").GetDecimal());
        Assert.Equal(0m, unchangedNutrients.GetProperty("fiberG").GetDecimal());

        using var ownerDelete = await owner.DeleteAsync($"/api/foods/custom/{foodId}");
        Assert.Equal(HttpStatusCode.NoContent, ownerDelete.StatusCode);
        AssertNoStore(ownerDelete);
        using var afterDelete = await owner.GetAsync($"/api/foods/{foodId}");
        Assert.Equal(HttpStatusCode.NotFound, afterDelete.StatusCode);
        using var logout = await owner.PostAsync("/api/auth/logout", content: null);
        Assert.Equal(HttpStatusCode.NoContent, logout.StatusCode);
        AssertNoStore(logout);
        using var revokedRead = await owner.GetAsync("/api/foods");
        Assert.Equal(HttpStatusCode.Unauthorized, revokedRead.StatusCode);
        AssertNoStore(revokedRead);
        using var cleanupOther = await other.DeleteAsync($"/api/foods/custom/{otherFoodId}");
        Assert.Equal(HttpStatusCode.NoContent, cleanupOther.StatusCode);
    }

    [Fact]
    public async Task Concurrent_custom_food_gtin_create_and_update_have_one_database_winner()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var (token, _) = await RegisterAndLoginAsync(factory, "race");
        using var first = AuthenticatedClient(factory, token);
        using var second = AuthenticatedClient(factory, token);

        var createResults = await Task.WhenAll(
            first.PostAsJsonAsync("/api/foods/custom", FoodWrite("Race alpha", "012345678905")),
            second.PostAsJsonAsync("/api/foods/custom", FoodWrite("Race beta", "012345678905")));
        await AssertConflictPair(createResults, HttpStatusCode.Created);
        var winningCreate = createResults.Single(r => r.StatusCode == HttpStatusCode.Created);
        using var winningCreateJson = JsonDocument.Parse(await winningCreate.Content.ReadAsStringAsync());
        var winnerId = winningCreateJson.RootElement.GetProperty("id").GetGuid();
        foreach (var response in createResults) response.Dispose();

        using var seedA = await first.PostAsJsonAsync("/api/foods/custom", FoodWrite("Update race A", "036000291452"));
        using var seedB = await first.PostAsJsonAsync("/api/foods/custom", FoodWrite("Update race B", "4006381333931"));
        Assert.Equal(HttpStatusCode.Created, seedA.StatusCode);
        Assert.Equal(HttpStatusCode.Created, seedB.StatusCode);
        var idA = JsonDocument.Parse(await seedA.Content.ReadAsStringAsync()).RootElement.GetProperty("id").GetGuid();
        var idB = JsonDocument.Parse(await seedB.Content.ReadAsStringAsync()).RootElement.GetProperty("id").GetGuid();
        var updateAttempts = new[]
        {
            (Id: idA, PreviousGtin: "00036000291452",
                Request: first.PutAsJsonAsync($"/api/foods/custom/{idA}", FoodWrite("Update race A", "5901234123457"))),
            (Id: idB, PreviousGtin: "04006381333931",
                Request: second.PutAsJsonAsync($"/api/foods/custom/{idB}", FoodWrite("Update race B", "5901234123457")))
        };
        var updateResults = await Task.WhenAll(updateAttempts.Select(attempt => attempt.Request));
        try
        {
            await AssertConflictPair(updateResults, HttpStatusCode.OK);
            for (var index = 0; index < updateAttempts.Length; index++)
            {
                var attempt = updateAttempts[index];
                using var persisted = await first.GetAsync($"/api/foods/{attempt.Id}");
                Assert.Equal(HttpStatusCode.OK, persisted.StatusCode);
                var persistedGtin = await ReadGtinAsync(persisted);
                Assert.Equal(updateResults[index].StatusCode == HttpStatusCode.OK
                    ? "05901234123457"
                    : attempt.PreviousGtin, persistedGtin);
            }
        }
        finally
        {
            foreach (var response in updateResults)
                response.Dispose();
        }

        using var winnerStillOwned = await first.GetAsync($"/api/foods/{winnerId}");
        Assert.Equal(HttpStatusCode.OK, winnerStillOwned.StatusCode);
    }

    [Fact]
    public async Task Shared_gtin_is_visible_immutable_and_custom_match_takes_owner_priority()
    {
        using var factory = CreateFactory(requireDependencies: true);
        var (ownerToken, _) = await RegisterAndLoginAsync(factory, "shared-owner");
        var (otherToken, _) = await RegisterAndLoginAsync(factory, "shared-other");
        using var owner = AuthenticatedClient(factory, ownerToken);
        using var other = AuthenticatedClient(factory, otherToken);

        var sharedId = Guid.NewGuid();
        var ownerFoodId = Guid.Empty;
        var otherFoodId = Guid.Empty;
        var ownerUniqueFoodId = Guid.Empty;
        var otherUniqueFoodId = Guid.Empty;
        var hiddenAheadId = Guid.Empty;
        var gtin = CreateValidGtin14();
        await InsertSharedFoodAsync(sharedId, gtin, $"ZZZ MM004 visibility shared sentinel {sharedId:N}");
        Exception? primaryFailure = null;
        try
        {
            using var hiddenAhead = await owner.PostAsJsonAsync("/api/foods/custom",
                FoodWrite($"AAA MM004 visibility shared sentinel {sharedId:N}"));
            Assert.Equal(HttpStatusCode.Created, hiddenAhead.StatusCode);
            using var hiddenAheadJson = JsonDocument.Parse(await hiddenAhead.Content.ReadAsStringAsync());
            hiddenAheadId = hiddenAheadJson.RootElement.GetProperty("id").GetGuid();

            using var sharedForOwner = await owner.GetAsync($"/api/foods/{sharedId}");
            using var sharedForOther = await other.GetAsync($"/api/foods/{sharedId}");
            Assert.Equal(HttpStatusCode.OK, sharedForOwner.StatusCode);
            Assert.Equal(HttpStatusCode.OK, sharedForOther.StatusCode);
            using var searchForOwner = await owner.GetAsync("/api/foods?q=" +
                Uri.EscapeDataString($"MM004 shared sentinel {sharedId:N}"));
            using var searchForOther = await other.GetAsync("/api/foods?q=" +
                Uri.EscapeDataString($"MM004 shared sentinel {sharedId:N}"));
            Assert.Equal(HttpStatusCode.OK, searchForOwner.StatusCode);
            Assert.Equal(HttpStatusCode.OK, searchForOther.StatusCode);
            using var ownerSearchJson = JsonDocument.Parse(await searchForOwner.Content.ReadAsStringAsync());
            using var otherSearchJson = JsonDocument.Parse(await searchForOther.Content.ReadAsStringAsync());
            Assert.Contains(sharedId, ReadIds(ownerSearchJson.RootElement));
            Assert.Contains(sharedId, ReadIds(otherSearchJson.RootElement));

            using var customCreate = await owner.PostAsJsonAsync("/api/foods/custom",
                FoodWrite("Owner match " + sharedId.ToString("N"), gtin));
            Assert.Equal(HttpStatusCode.Created, customCreate.StatusCode);
            using var customJson = JsonDocument.Parse(await customCreate.Content.ReadAsStringAsync());
            ownerFoodId = customJson.RootElement.GetProperty("id").GetGuid();
            using var otherCustom = await other.PostAsJsonAsync("/api/foods/custom",
                FoodWrite("Other match " + sharedId.ToString("N"), gtin));
            Assert.Equal(HttpStatusCode.Created, otherCustom.StatusCode);
            using var otherCustomJson = JsonDocument.Parse(await otherCustom.Content.ReadAsStringAsync());
            otherFoodId = otherCustomJson.RootElement.GetProperty("id").GetGuid();

            using var ownerBarcode = await owner.GetAsync($"/api/foods/barcode/{gtin}");
            using var otherBarcode = await other.GetAsync($"/api/foods/barcode/{gtin}");
            Assert.Equal(HttpStatusCode.OK, ownerBarcode.StatusCode);
            Assert.Equal(HttpStatusCode.OK, otherBarcode.StatusCode);
            using var ownerBarcodeJson = JsonDocument.Parse(await ownerBarcode.Content.ReadAsStringAsync());
            using var otherBarcodeJson = JsonDocument.Parse(await otherBarcode.Content.ReadAsStringAsync());
            Assert.Equal(ownerFoodId, ownerBarcodeJson.RootElement.GetProperty("id").GetGuid());
            Assert.Equal(otherFoodId, otherBarcodeJson.RootElement.GetProperty("id").GetGuid());
            Assert.NotEqual(sharedId, ownerBarcodeJson.RootElement.GetProperty("id").GetGuid());
            Assert.NotEqual(sharedId, otherBarcodeJson.RootElement.GetProperty("id").GetGuid());
            using (var removeOtherMatch = await other.DeleteAsync($"/api/foods/custom/{otherFoodId}"))
            {
                Assert.Equal(HttpStatusCode.NoContent, removeOtherMatch.StatusCode);
                otherFoodId = Guid.Empty;
                AssertNoStore(removeOtherMatch);
            }
            using (var sharedFallback = await other.GetAsync($"/api/foods/barcode/{gtin}"))
            {
                Assert.Equal(HttpStatusCode.OK, sharedFallback.StatusCode);
                using var fallbackJson = JsonDocument.Parse(await sharedFallback.Content.ReadAsStringAsync());
                Assert.Equal(sharedId, fallbackJson.RootElement.GetProperty("id").GetGuid());
            }

            var unsharedGtin = CreateValidGtin14();
            while (unsharedGtin == gtin)
                unsharedGtin = CreateValidGtin14();
            using var ownerUniqueCreate = await owner.PostAsJsonAsync("/api/foods/custom",
                FoodWrite("Owner unique shared-absent", unsharedGtin));
            using var otherUniqueCreate = await other.PostAsJsonAsync("/api/foods/custom",
                FoodWrite("Other unique shared-absent", unsharedGtin));
            Assert.Equal(HttpStatusCode.Created, ownerUniqueCreate.StatusCode);
            Assert.Equal(HttpStatusCode.Created, otherUniqueCreate.StatusCode);
            using var ownerUniqueJson = JsonDocument.Parse(await ownerUniqueCreate.Content.ReadAsStringAsync());
            using var otherUniqueJson = JsonDocument.Parse(await otherUniqueCreate.Content.ReadAsStringAsync());
            ownerUniqueFoodId = ownerUniqueJson.RootElement.GetProperty("id").GetGuid();
            otherUniqueFoodId = otherUniqueJson.RootElement.GetProperty("id").GetGuid();
            using var ownerUniqueLookup = await owner.GetAsync($"/api/foods/barcode/{unsharedGtin}");
            using var otherUniqueLookup = await other.GetAsync($"/api/foods/barcode/{unsharedGtin}");
            Assert.Equal(HttpStatusCode.OK, ownerUniqueLookup.StatusCode);
            Assert.Equal(HttpStatusCode.OK, otherUniqueLookup.StatusCode);
            using var ownerUniqueLookupJson = JsonDocument.Parse(await ownerUniqueLookup.Content.ReadAsStringAsync());
            using var otherUniqueLookupJson = JsonDocument.Parse(await otherUniqueLookup.Content.ReadAsStringAsync());
            Assert.Equal(ownerUniqueFoodId, ownerUniqueLookupJson.RootElement.GetProperty("id").GetGuid());
            Assert.Equal(otherUniqueFoodId, otherUniqueLookupJson.RootElement.GetProperty("id").GetGuid());

            using var boundedOtherSearch = await other.GetAsync("/api/foods?q=MM004%20visibility%20shared%20sentinel&page=1&pageSize=1");
            Assert.Equal(HttpStatusCode.OK, boundedOtherSearch.StatusCode);
            using var boundedJson = JsonDocument.Parse(await boundedOtherSearch.Content.ReadAsStringAsync());
            Assert.Equal(new[] { sharedId }, ReadIds(boundedJson.RootElement));
            Assert.False(boundedJson.RootElement.GetProperty("hasNext").GetBoolean());
            using var boundedOwnerSearch = await owner.GetAsync("/api/foods?q=MM004%20visibility%20shared%20sentinel&page=1&pageSize=1");
            using var boundedOwnerJson = JsonDocument.Parse(await boundedOwnerSearch.Content.ReadAsStringAsync());
            Assert.True(boundedOwnerJson.RootElement.GetProperty("hasNext").GetBoolean());
            Assert.Contains(hiddenAheadId, ReadIds(boundedOwnerJson.RootElement));

            using var otherSearchAfterCustom = await other.GetAsync("/api/foods?q=" +
                Uri.EscapeDataString($"Owner match {sharedId:N}"));
            Assert.Equal(HttpStatusCode.OK, otherSearchAfterCustom.StatusCode);
            using var hiddenJson = JsonDocument.Parse(await otherSearchAfterCustom.Content.ReadAsStringAsync());
            Assert.DoesNotContain(ownerFoodId, ReadIds(hiddenJson.RootElement));

            using var sharedUpdate = await owner.PutAsJsonAsync($"/api/foods/custom/{sharedId}", FoodWrite("forbidden"));
            using var sharedDelete = await owner.DeleteAsync($"/api/foods/custom/{sharedId}");
            Assert.Equal(HttpStatusCode.NotFound, sharedUpdate.StatusCode);
            Assert.Equal(HttpStatusCode.NotFound, sharedDelete.StatusCode);
            using var sharedStillPresent = await other.GetAsync($"/api/foods/{sharedId}");
            Assert.Equal(HttpStatusCode.OK, sharedStillPresent.StatusCode);
        }
        catch (Exception exception)
        {
            primaryFailure = exception;
        }
        var cleanupFailures = new List<string>();
        var cleanupTargets = new (Guid Id, HttpClient Client)[]
        {
            (ownerFoodId, owner), (otherFoodId, other),
            (ownerUniqueFoodId, owner), (otherUniqueFoodId, other),
            (hiddenAheadId, owner)
        };
        foreach (var (id, client) in cleanupTargets)
        {
            if (id == Guid.Empty)
                continue;
            try
            {
                using var cleanup = await client.DeleteAsync($"/api/foods/custom/{id}");
                if (cleanup.StatusCode != HttpStatusCode.NoContent)
                    cleanupFailures.Add($"Delete {id:D} returned {(int)cleanup.StatusCode}.");
            }
            catch (Exception exception)
            {
                cleanupFailures.Add($"Delete {id:D} threw {exception.GetType().Name}: {exception.Message}");
            }
        }
        try
        {
            await DeleteSharedFoodAsync(sharedId);
        }
        catch (Exception exception)
        {
            cleanupFailures.Add($"Shared fixture cleanup threw {exception.GetType().Name}: {exception.Message}");
        }
        if (primaryFailure is not null)
        {
            if (cleanupFailures.Count > 0)
                primaryFailure.Data["MM004 cleanup failures"] = string.Join(Environment.NewLine, cleanupFailures);
            ExceptionDispatchInfo.Capture(primaryFailure).Throw();
        }
        Assert.Empty(cleanupFailures);
    }

    private static async Task AssertConflictPair(HttpResponseMessage[] responses, HttpStatusCode success)
    {
        Assert.Equal(2, responses.Length);
        Assert.Single(responses, response => response.StatusCode == success);
        Assert.Single(responses, response => response.StatusCode == HttpStatusCode.Conflict);
        foreach (var conflict in responses.Where(response => response.StatusCode == HttpStatusCode.Conflict))
        {
            AssertNoStore(conflict);
            var body = await conflict.Content.ReadAsStringAsync();
            foreach (var storageDetail in new[] { "UX_Foods_CustomGtin", "23505", "PostgresException", "INSERT INTO" })
                Assert.DoesNotContain(storageDetail, body, StringComparison.OrdinalIgnoreCase);
            Assert.DoesNotContain("012345678905", body, StringComparison.Ordinal);
            Assert.DoesNotContain("5901234123457", body, StringComparison.Ordinal);
        }
    }

    private static async Task<string?> ReadGtinAsync(HttpResponseMessage response)
    {
        using var json = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        return json.RootElement.GetProperty("gtin").ValueKind == JsonValueKind.Null
            ? null
            : json.RootElement.GetProperty("gtin").GetString();
    }

    private static Guid[] ReadIds(JsonElement root) =>
        root.GetProperty("items").EnumerateArray().Select(item => item.GetProperty("id").GetGuid()).ToArray();

    private static async Task<Guid> CreateFoodAsync(HttpClient client, FoodInput input)
    {
        using var response = await client.PostAsJsonAsync("/api/foods/custom", input);
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        using var json = JsonDocument.Parse(await response.Content.ReadAsStringAsync());
        return json.RootElement.GetProperty("id").GetGuid();
    }

    private static async Task InsertSharedFoodAsync(Guid id, string gtin, string name)
    {
        await using var connection = new NpgsqlConnection(RequiredDatabase());
        await connection.OpenAsync();
        await using var command = new NpgsqlCommand(
            """
            INSERT INTO "Foods"
                ("Id", "OwnerId", "Name", "Brand", "Gtin", "Source", "SourceId",
                 "EnergyKcal", "ProteinG", "CarbohydrateG", "FatG", "CarbohydrateBasis",
                 "FiberG", "SugarsG", "SodiumMg")
            VALUES
                (@id, NULL, @name, 'MM004 test brand', @gtin, 'fixture', @sourceId,
                 100, 4, 12, 3, 'total', NULL, NULL, NULL)
            """, connection);
        command.Parameters.AddWithValue("id", id);
        command.Parameters.AddWithValue("name", name);
        command.Parameters.AddWithValue("gtin", gtin);
        command.Parameters.AddWithValue("sourceId", $"mm004-test-{id:N}");
        await command.ExecuteNonQueryAsync();
    }

    private static async Task DeleteSharedFoodAsync(Guid id)
    {
        await using var connection = new NpgsqlConnection(RequiredDatabase());
        await connection.OpenAsync();
        await using var command = new NpgsqlCommand(
            """DELETE FROM "Foods" WHERE "Id" = @id AND "OwnerId" IS NULL AND "SourceId" = @sourceId""",
            connection);
        command.Parameters.AddWithValue("id", id);
        command.Parameters.AddWithValue("sourceId", $"mm004-test-{id:N}");
        var deleted = await command.ExecuteNonQueryAsync();
        Assert.InRange(deleted, 0, 1);
    }

    private static string CreateValidGtin14()
    {
        var digits = Random.Shared.NextInt64(0, 10_000_000_000_000L).ToString("D13",
            System.Globalization.CultureInfo.InvariantCulture);
        var sum = 0;
        for (int index = digits.Length - 1, weight = 3; index >= 0; index--, weight = 4 - weight)
            sum += (digits[index] - '0') * weight;
        return digits + ((10 - sum % 10) % 10).ToString(System.Globalization.CultureInfo.InvariantCulture);
    }

    private static string RequiredDatabase() =>
        Environment.GetEnvironmentVariable("MM002_TEST_POSTGRES")
        ?? throw new InvalidOperationException("MM002_TEST_POSTGRES must identify the dedicated disposable PostgreSQL fixture.");

    private static HttpClient AuthenticatedClient(WebApplicationFactory<Program> factory, string token)
    {
        var client = factory.CreateClient();
        client.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", token);
        return client;
    }

    private static async Task<(string Token, Guid Id)> RegisterAndLoginAsync(WebApplicationFactory<Program> factory, string suffix)
    {
        var email = $"food-{suffix}-{Guid.NewGuid():N}@example.test";
        const string password = "Synthetic-password-938!";
        using var registration = await factory.CreateClient().PostAsJsonAsync("/api/auth/register",
            new { name = "Synthetic Food User", email, password });
        Assert.Equal(HttpStatusCode.Created, registration.StatusCode);
        using var login = await factory.CreateClient().PostAsJsonAsync("/api/auth/login", new { email, password });
        Assert.Equal(HttpStatusCode.OK, login.StatusCode);
        using var json = JsonDocument.Parse(await login.Content.ReadAsStringAsync());
        var token = json.RootElement.GetProperty("accessToken").GetString()!;
        var parts = token.Split('.');
        var payload = parts[1].Replace('-', '+').Replace('_', '/');
        payload = payload.PadRight(payload.Length + (4 - payload.Length % 4) % 4, '=');
        using var tokenJson = JsonDocument.Parse(Convert.FromBase64String(payload));
        return (token, Guid.Parse(tokenJson.RootElement.GetProperty("sub").GetString()!));
    }

    private static FoodInput FoodWrite(string name, string? gtin = null, decimal? fiber = null, decimal energy = 100m,
        string? brand = null) =>
        new(name, brand, gtin, new Nutrients(energy, 4m, 12m, 3m, "total", fiber, null, null));

    private static WebApplicationFactory<Program> CreateFactory(bool requireDependencies)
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
        });
    }

    private static void AssertNoStore(HttpResponseMessage response)
    {
        Assert.True(HasNoStore(response), $"Expected no-store cache policy, got {string.Join(",", response.Headers.CacheControl)}.");
    }

    private static bool HasNoStore(HttpResponseMessage response)
    {
        var values = response.Headers.TryGetValues("Cache-Control", out var headers)
            ? headers
            : response.Content.Headers.TryGetValues("Cache-Control", out var content) ? content : [];
        return values.Any(value => value.Split(',').Any(part =>
            string.Equals(part.Trim(), "no-store", StringComparison.OrdinalIgnoreCase)));
    }

    private sealed record Nutrients(decimal energyKcal, decimal proteinG, decimal carbohydrateG, decimal fatG,
        string carbohydrateBasis, decimal? fiberG, decimal? sugarsG, decimal? sodiumMg);
    private sealed record FoodInput(string name, string? brand, string? gtin, Nutrients per100g);
}
