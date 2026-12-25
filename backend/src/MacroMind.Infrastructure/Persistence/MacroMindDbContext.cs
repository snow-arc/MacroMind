using Microsoft.EntityFrameworkCore;

namespace MacroMind.Infrastructure.Persistence;

public sealed class MacroMindDbContext(DbContextOptions<MacroMindDbContext> options) : DbContext(options)
{
}
