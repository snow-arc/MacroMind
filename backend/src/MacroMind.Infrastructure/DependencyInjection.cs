using MacroMind.Infrastructure.Health;
using MacroMind.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;

namespace MacroMind.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(
        this IServiceCollection services, IConfiguration configuration)
    {
        services.AddSingleton<DependencyReadiness>();
        services.AddDbContext<MacroMindDbContext>(options =>
        {
            var connectionString = configuration.GetConnectionString("MacroMind");
            if (string.IsNullOrWhiteSpace(connectionString))
            {
                throw new InvalidOperationException(
                    "Configure ConnectionStrings__MacroMind before resolving the database context.");
            }

            options.UseNpgsql(connectionString);
        });

        return services;
    }
}
