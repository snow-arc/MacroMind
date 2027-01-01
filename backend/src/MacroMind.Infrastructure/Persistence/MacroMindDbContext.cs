using MacroMind.Application.Auth;
using MacroMind.Domain.Auth;
using MacroMind.Domain.Foods;
using MacroMind.Domain.Profiles;
using Microsoft.EntityFrameworkCore;

namespace MacroMind.Infrastructure.Persistence;

public sealed class MacroMindDbContext(DbContextOptions<MacroMindDbContext> options) : DbContext(options)
{
    internal const string NormalizedEmailIndex = "IX_Users_NormalizedEmail";
    public DbSet<UserAccount> Users => Set<UserAccount>();
    public DbSet<ProfileRevision> ProfileRevisions => Set<ProfileRevision>();
    public DbSet<Food> Foods => Set<Food>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        var user = modelBuilder.Entity<UserAccount>();
        user.ToTable("Users");
        user.HasKey(x => x.Id);
        user.Property(x => x.Id).ValueGeneratedNever();
        user.Property(x => x.Name).HasMaxLength(AccountService.MaxNameLength).IsRequired();
        user.Property(x => x.Email).HasMaxLength(AccountService.MaxEmailLength).IsRequired();
        user.Property(x => x.NormalizedEmail).HasMaxLength(AccountService.MaxEmailLength).IsRequired();
        user.Property(x => x.PasswordHash).HasMaxLength(60).IsRequired();
        user.HasIndex(x => x.NormalizedEmail).IsUnique().HasDatabaseName(NormalizedEmailIndex);

        var profile = modelBuilder.Entity<ProfileRevision>();
        profile.ToTable("ProfileRevisions");
        profile.HasKey(row => new { row.OwnerId, row.Revision });
        profile.HasOne<UserAccount>().WithMany().HasForeignKey(row => row.OwnerId).OnDelete(DeleteBehavior.Cascade);
        profile.HasIndex(row => new { row.OwnerId, row.EffectiveDate, row.Revision }).IsDescending(false, true, true);
        profile.Property(row => row.TimeZone).HasMaxLength(255);
        profile.Property(row => row.HeightCm).HasPrecision(5, 2);
        profile.Property(row => row.WeightKg).HasPrecision(6, 2);
        profile.Property(row => row.LeanMassKg).HasPrecision(6, 2);
        profile.Property(row => row.BiologicalSex).HasMaxLength(6);
        profile.Property(row => row.GoalPreference).HasMaxLength(8);

        modelBuilder.ApplyConfiguration(new FoodConfiguration());
    }
}
