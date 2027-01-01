using System.Text.Json;
using MacroMind.Domain.Foods;

namespace MacroMind.Api.DTOs.Foods;

internal sealed record FoodWriteDto(string? Name, string? Brand, string? Gtin, NutrientsWriteDto? Per100g);

internal sealed record NutrientsWriteDto(JsonElement EnergyKcal, JsonElement ProteinG, JsonElement CarbohydrateG,
    JsonElement FatG, string? CarbohydrateBasis, JsonElement FiberG, JsonElement SugarsG, JsonElement SodiumMg);

public sealed record FoodPageDto(FoodResponseDto[] Items, int Page, int PageSize, bool HasNext);

public sealed record FoodResponseDto(Guid Id, string Name, string? Brand, string? Gtin, bool IsCustom,
    string Source, string? SourceId, NutrientsResponseDto Per100g)
{
    internal static FoodResponseDto From(Food food) =>
        new(food.Id, food.Name, food.Brand, food.Gtin, food.OwnerId.HasValue, food.Source, food.SourceId,
            new NutrientsResponseDto(food.EnergyKcal, food.ProteinG, food.CarbohydrateG, food.FatG,
                food.CarbohydrateBasis, food.FiberG, food.SugarsG, food.SodiumMg));
}

public sealed record NutrientsResponseDto(decimal EnergyKcal, decimal ProteinG, decimal CarbohydrateG,
    decimal FatG, string CarbohydrateBasis, decimal? FiberG, decimal? SugarsG, decimal? SodiumMg);
