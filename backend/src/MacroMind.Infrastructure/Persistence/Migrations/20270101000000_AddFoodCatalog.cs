using Microsoft.EntityFrameworkCore.Infrastructure;
using Microsoft.EntityFrameworkCore.Migrations;
using NpgsqlTypes;

namespace MacroMind.Infrastructure.Persistence.Migrations;

[DbContext(typeof(MacroMindDbContext))]
[Migration("20270101000000_AddFoodCatalog")]
public sealed class AddFoodCatalog : Migration
{
    protected override void Up(MigrationBuilder migrationBuilder)
    {
        migrationBuilder.CreateTable(
            name: "Foods",
            columns: table => new
            {
                Id = table.Column<Guid>(type: "uuid", nullable: false),
                OwnerId = table.Column<Guid>(type: "uuid", nullable: true),
                Name = table.Column<string>(type: "character varying(160)", maxLength: 160, nullable: false),
                Brand = table.Column<string>(type: "character varying(120)", maxLength: 120, nullable: true),
                Gtin = table.Column<string>(type: "character varying(14)", maxLength: 14, nullable: true),
                Source = table.Column<string>(type: "text", nullable: false),
                SourceId = table.Column<string>(type: "text", nullable: true),
                EnergyKcal = table.Column<decimal>(type: "numeric(7,3)", precision: 7, scale: 3, nullable: false),
                ProteinG = table.Column<decimal>(type: "numeric(6,3)", precision: 6, scale: 3, nullable: false),
                CarbohydrateG = table.Column<decimal>(type: "numeric(6,3)", precision: 6, scale: 3, nullable: false),
                FatG = table.Column<decimal>(type: "numeric(6,3)", precision: 6, scale: 3, nullable: false),
                CarbohydrateBasis = table.Column<string>(type: "character varying(9)", maxLength: 9, nullable: false),
                FiberG = table.Column<decimal>(type: "numeric(6,3)", precision: 6, scale: 3, nullable: true),
                SugarsG = table.Column<decimal>(type: "numeric(6,3)", precision: 6, scale: 3, nullable: true),
                SodiumMg = table.Column<decimal>(type: "numeric(9,3)", precision: 9, scale: 3, nullable: true),
                SearchVector = table.Column<NpgsqlTsVector>(type: "tsvector", nullable: false, stored: true,
                    computedColumnSql: """to_tsvector('pg_catalog.simple'::regconfig, "Name" || ' ' || coalesce("Brand", ''))""")
            },
            constraints: table =>
            {
                table.PrimaryKey("PK_Foods", row => row.Id);
                table.ForeignKey("FK_Foods_Users_OwnerId", row => row.OwnerId, "Users", "Id",
                    onDelete: ReferentialAction.Cascade);
                table.CheckConstraint("CK_Foods_CustomProvenance",
                    "\"OwnerId\" IS NULL OR (\"Source\" = 'manual' AND \"SourceId\" IS NULL)");
            });

        migrationBuilder.CreateIndex("IX_Foods_OwnerId", "Foods", "OwnerId");
        migrationBuilder.CreateIndex("IX_Foods_SearchVector", "Foods", "SearchVector")
            .Annotation("Npgsql:IndexMethod", "gin");
        migrationBuilder.CreateIndex("UX_Foods_SharedGtin", "Foods", "Gtin",
            unique: true, filter: "\"OwnerId\" IS NULL AND \"Gtin\" IS NOT NULL");
        migrationBuilder.CreateIndex("UX_Foods_CustomGtin", "Foods", new[] { "OwnerId", "Gtin" },
            unique: true, filter: "\"OwnerId\" IS NOT NULL AND \"Gtin\" IS NOT NULL");
        migrationBuilder.CreateIndex("UX_Foods_SharedSource", "Foods", new[] { "Source", "SourceId" },
            unique: true, filter: "\"OwnerId\" IS NULL AND \"SourceId\" IS NOT NULL");
    }

    protected override void Down(MigrationBuilder migrationBuilder) => migrationBuilder.DropTable("Foods");
}
