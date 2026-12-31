using System.Threading.RateLimiting;

namespace MacroMind.Api.Policies;

internal static class AuthRateLimiting
{
    internal const string Register = "auth-register";
    internal const string Login = "auth-login";
    internal const string Refresh = "auth-refresh";

    public static void AddAuthRateLimiting(this IServiceCollection services) =>
        services.AddRateLimiter(options =>
        {
            options.RejectionStatusCode = StatusCodes.Status429TooManyRequests;
            options.AddPolicy(Register, context => Limit(context, 3));
            options.AddPolicy(Login, context => Limit(context, 5));
            options.AddPolicy(Refresh, context => Limit(context, 12));
        });

    private static RateLimitPartition<string> Limit(HttpContext context, int permits)
    {
        var ip = context.Connection.RemoteIpAddress;
        if (ip?.IsIPv4MappedToIPv6 == true)
            ip = ip.MapToIPv4();

        return RateLimitPartition.GetFixedWindowLimiter(ip?.ToString() ?? "unknown", _ => new()
        {
            PermitLimit = permits,
            Window = TimeSpan.FromMinutes(1),
            QueueLimit = 0,
            AutoReplenishment = true
        });
    }
}
