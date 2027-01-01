namespace MacroMind.Domain.Foods;

public sealed record NutrientsPer100g(decimal EnergyKcal, decimal ProteinG, decimal CarbohydrateG,
    decimal FatG, string CarbohydrateBasis, decimal? FiberG, decimal? SugarsG, decimal? SodiumMg);

public sealed record FoodValues(string Name, string? Brand, string? Gtin, NutrientsPer100g Per100g);
