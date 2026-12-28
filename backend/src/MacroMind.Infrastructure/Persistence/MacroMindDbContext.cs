using MacroMind.Application.Auth;
using MacroMind.Domain.Auth;
using Microsoft.EntityFrameworkCore;

namespace MacroMind.Infrastructure.Persistence;

public sealed class MacroMindDbContext(DbContextOptions<MacroMindDbContext> options) : DbContext(options)
{
    internal const string NormalizedEmailIndex = "IX_Users_NormalizedEmail";
    public DbSet<UserAccount> Users => Set<UserAccount>();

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
    }
}
