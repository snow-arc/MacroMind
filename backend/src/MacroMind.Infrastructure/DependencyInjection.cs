using MacroMind.Application.Auth;
using MacroMind.Application.Foods;
using MacroMind.Application.Interfaces.Health;
using MacroMind.Application.Profiles;
using MacroMind.Infrastructure.Auth;
using MacroMind.Infrastructure.Foods;
using MacroMind.Infrastructure.Health;
using MacroMind.Infrastructure.Persistence;
using MacroMind.Infrastructure.Profiles;
using Microsoft.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore.Diagnostics;
using Microsoft.Extensions.Configuration;
using Microsoft.Extensions.DependencyInjection;
using Npgsql;

namespace MacroMind.Infrastructure;

public static class DependencyInjection
{
    public static IServiceCollection AddInfrastructure(
        this IServiceCollection services, IConfiguration configuration)
    {
        services.AddSingleton<IDependencyReadiness, DependencyReadiness>();
        services.AddDbContext<MacroMindDbContext>(options =>
        {
            options.UseNpgsql(GetRedactedConnectionString(configuration), postgres => postgres.CommandTimeout(5))
                .EnableSensitiveDataLogging(false)
                .ConfigureWarnings(warnings => warnings.Ignore(
                    CoreEventId.SaveChangesFailed, CoreEventId.QueryIterationFailed,
                    RelationalEventId.CommandError, RelationalEventId.ConnectionError));
        });
        services.AddScoped<IUserAccounts, PostgresUserAccounts>();
        services.AddSingleton<IPasswordHasher, BcryptPasswordHasher>();
        services.AddSingleton<IAuthSessionStore, RedisAuthSessions>();
        services.AddSingleton<IAccessTokenIssuer, JwtAccessTokenIssuer>();
        services.AddScoped<IProfileRevisions, PostgresProfileRevisions>();
        services.AddScoped<IFoodCatalog, PostgresFoodCatalog>();

        return services;
    }

    private static string? GetRedactedConnectionString(IConfiguration configuration)
    {
        var value = configuration.GetConnectionString("MacroMind");
        if (string.IsNullOrWhiteSpace(value))
            return null;

        try
        {
            return new NpgsqlConnectionStringBuilder(value)
            {
                IncludeErrorDetail = false,
                LogParameters = false
            }.ConnectionString;
        }
        catch (ArgumentException)
        {
            // Do not let configuration parsing emit provider diagnostics containing the raw input.
            // No usable connection is configured; auth reports a sanitized dependency failure.
            return null;
        }
    }
}
