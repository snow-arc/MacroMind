using MacroMind.Domain.Auth;
using MacroMind.Domain.Foods;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Metadata.Builders;
using NpgsqlTypes;

namespace MacroMind.Infrastructure.Persistence;

internal sealed class FoodConfiguration : IEntityTypeConfiguration<Food>
{
    internal const string Table = "Foods";
    internal const string CustomGtinIndex = "UX_Foods_CustomGtin";
    internal const string SearchVector = "SearchVector";

    public void Configure(EntityTypeBuilder<Food> food)
    {
        food.ToTable(Table, table => table.HasCheckConstraint("CK_Foods_CustomProvenance",
            "\"OwnerId\" IS NULL OR (\"Source\" = 'manual' AND \"SourceId\" IS NULL)"));
        food.HasKey(row => row.Id);
        food.Property(row => row.Id).ValueGeneratedNever();
        food.HasOne<UserAccount>().WithMany().HasForeignKey(row => row.OwnerId).OnDelete(DeleteBehavior.Cascade);
        food.HasIndex(row => row.OwnerId);
        food.Property(row => row.Name).HasMaxLength(160);
        food.Property(row => row.Brand).HasMaxLength(120);
        food.Property(row => row.Gtin).HasMaxLength(14);
        food.Property(row => row.CarbohydrateBasis).HasMaxLength(9);
        food.Property(row => row.EnergyKcal).HasPrecision(7, 3);
        food.Property(row => row.ProteinG).HasPrecision(6, 3);
        food.Property(row => row.CarbohydrateG).HasPrecision(6, 3);
        food.Property(row => row.FatG).HasPrecision(6, 3);
        food.Property(row => row.FiberG).HasPrecision(6, 3);
        food.Property(row => row.SugarsG).HasPrecision(6, 3);
        food.Property(row => row.SodiumMg).HasPrecision(9, 3);

        food.HasIndex(row => row.Gtin).IsUnique().HasDatabaseName("UX_Foods_SharedGtin")
            .HasFilter("\"OwnerId\" IS NULL AND \"Gtin\" IS NOT NULL");
        food.HasIndex(row => new { row.OwnerId, row.Gtin }).IsUnique().HasDatabaseName(CustomGtinIndex)
            .HasFilter("\"OwnerId\" IS NOT NULL AND \"Gtin\" IS NOT NULL");
        food.HasIndex(row => new { row.Source, row.SourceId }).IsUnique().HasDatabaseName("UX_Foods_SharedSource")
            .HasFilter("\"OwnerId\" IS NULL AND \"SourceId\" IS NOT NULL");

        food.Property<NpgsqlTsVector>(SearchVector).IsRequired().HasComputedColumnSql(
            """to_tsvector('pg_catalog.simple'::regconfig, "Name" || ' ' || coalesce("Brand", ''))""", stored: true);
        food.HasIndex(SearchVector).HasMethod("gin");
    }
}
