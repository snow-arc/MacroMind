namespace MacroMind.Domain.Foods;

public sealed class Food
{
    private Food() { }

    public static Food Custom(Guid ownerId, Guid id, FoodValues values) => new()
    {
        OwnerId = ownerId,
        Id = id,
        Name = values.Name,
        Brand = values.Brand,
        Gtin = values.Gtin,
        Source = "manual",
        EnergyKcal = values.Per100g.EnergyKcal,
        ProteinG = values.Per100g.ProteinG,
        CarbohydrateG = values.Per100g.CarbohydrateG,
        FatG = values.Per100g.FatG,
        CarbohydrateBasis = values.Per100g.CarbohydrateBasis,
        FiberG = values.Per100g.FiberG,
        SugarsG = values.Per100g.SugarsG,
        SodiumMg = values.Per100g.SodiumMg
    };

    public Guid Id { get; private set; }
    public Guid? OwnerId { get; private set; }
    public string Name { get; private set; } = null!;
    public string? Brand { get; private set; }
    public string? Gtin { get; private set; }
    public string Source { get; private set; } = null!;
    public string? SourceId { get; private set; }
    public decimal EnergyKcal { get; private set; }
    public decimal ProteinG { get; private set; }
    public decimal CarbohydrateG { get; private set; }
    public decimal FatG { get; private set; }
    public string CarbohydrateBasis { get; private set; } = null!;
    public decimal? FiberG { get; private set; }
    public decimal? SugarsG { get; private set; }
    public decimal? SodiumMg { get; private set; }
}
