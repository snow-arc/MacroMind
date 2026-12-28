using System.Net;
using MacroMind.Application.Auth;
using Microsoft.Extensions.Configuration;
using StackExchange.Redis;

namespace MacroMind.Infrastructure.Auth;

internal static class AuthRedisConfiguration
{
    internal const string ConnectionKey = "AuthRedis:ConnectionString";

    internal static ConfigurationOptions Parse(IConfiguration configuration)
    {
        var configured = configuration[ConnectionKey];
        if (string.IsNullOrWhiteSpace(configured))
            throw new AuthDependencyUnavailableException();

        var options = ConfigurationOptions.Parse(configured);
        if (options.EndPoints.Count != 1 || options.EndPoints[0] is not (IPEndPoint or DnsEndPoint) ||
            !string.IsNullOrEmpty(options.ServiceName) || options.Proxy != Proxy.None || options.Tunnel is not null)
            throw new AuthDependencyUnavailableException();

        options.SetDefaultPorts();
        var general = configuration["Redis:ConnectionString"];
        if (!string.IsNullOrWhiteSpace(general))
        {
            var other = ConfigurationOptions.Parse(general);
            other.SetDefaultPorts();
            if (other.EndPoints.Any(endpoint => EndpointIdentity(endpoint) == EndpointIdentity(options.EndPoints[0])))
                throw new AuthDependencyUnavailableException();
        }

        options.TieBreaker = "";
        options.AllowAdmin = true; // The only CONFIG operation used is read-only CONFIG GET save.
        options.BacklogPolicy = BacklogPolicy.FailFast;
        return options;
    }

    internal static async Task<bool> IsVolatilePrimaryAsync(ConnectionMultiplexer connection)
    {
        var endpoints = connection.GetEndPoints();
        if (endpoints.Length != 1)
            return false;
        var server = connection.GetServer(endpoints[0]);
        if (!server.IsConnected || server.IsReplica || server.ServerType != ServerType.Standalone ||
            server.Version.Major < 7)
            return false;

        // Check again on use, including after automatic reconnection. Deployment must still
        // prevent loading old state at startup and must not reconfigure the server while in use.
        var infoTask = server.InfoAsync("all", CommandFlags.DemandMaster);
        var saveTask = server.ConfigGetAsync("save", CommandFlags.DemandMaster);
        await Task.WhenAll(infoTask, saveTask);
        var settings = (await infoTask).SelectMany(section => section).ToLookup(entry => entry.Key, entry => entry.Value);
        return settings["redis_mode"].SequenceEqual(["standalone"]) &&
            settings["role"].SequenceEqual(["master"]) &&
            settings["connected_slaves"].SequenceEqual(["0"]) &&
            settings["aof_enabled"].SequenceEqual(["0"]) &&
            (await saveTask) is [{ Key: "save", Value: "" }];
    }

    private static (string Host, int Port) EndpointIdentity(EndPoint endpoint)
    {
        var (host, port) = endpoint switch
        {
            IPEndPoint ip => (ip.Address.ToString(), ip.Port),
            DnsEndPoint dns => (dns.Host.TrimEnd('.').ToLowerInvariant(), dns.Port),
            _ => ("", 0)
        };

        if (IPAddress.TryParse(host, out var address))
        {
            if (address.IsIPv4MappedToIPv6)
                address = address.MapToIPv4();
            host = IPAddress.IsLoopback(address) ? "localhost" : address.ToString();
        }
        return (host, port);
    }
}
