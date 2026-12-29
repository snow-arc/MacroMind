using System;
using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

namespace MacroMind.Infrastructure.Persistence.Migrations
{
    /// <inheritdoc />
    public partial class AddProfileRevisions : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "ProfileRevisions",
                columns: table => new
                {
                    OwnerId = table.Column<Guid>(type: "uuid", nullable: false),
                    Revision = table.Column<long>(type: "bigint", nullable: false),
                    TimeZone = table.Column<string>(type: "character varying(255)", maxLength: 255, nullable: false),
                    AgeYears = table.Column<int>(type: "integer", nullable: false),
                    HeightCm = table.Column<decimal>(type: "numeric(5,2)", precision: 5, scale: 2, nullable: false),
                    WeightKg = table.Column<decimal>(type: "numeric(6,2)", precision: 6, scale: 2, nullable: false),
                    BiologicalSex = table.Column<string>(type: "character varying(6)", maxLength: 6, nullable: true),
                    GoalPreference = table.Column<string>(type: "character varying(8)", maxLength: 8, nullable: false),
                    LeanMassKg = table.Column<decimal>(type: "numeric(6,2)", precision: 6, scale: 2, nullable: true),
                    RecordedAtUtc = table.Column<DateTime>(type: "timestamp with time zone", nullable: false),
                    LocalDate = table.Column<DateOnly>(type: "date", nullable: false),
                    EffectiveDate = table.Column<DateOnly>(type: "date", nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_ProfileRevisions", x => new { x.OwnerId, x.Revision });
                    table.ForeignKey(
                        name: "FK_ProfileRevisions_Users_OwnerId",
                        column: x => x.OwnerId,
                        principalTable: "Users",
                        principalColumn: "Id",
                        onDelete: ReferentialAction.Cascade);
                });

            migrationBuilder.CreateIndex(
                name: "IX_ProfileRevisions_OwnerId_EffectiveDate_Revision",
                table: "ProfileRevisions",
                columns: new[] { "OwnerId", "EffectiveDate", "Revision" },
                descending: new[] { false, true, true });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "ProfileRevisions");
        }
    }
}
