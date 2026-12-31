using MacroMind.Api.Auth;
using MacroMind.Api.Authentication;
using MacroMind.Api.Policies;
using MacroMind.Api.Serialization.Auth;
using MacroMind.Infrastructure.Options;
using Microsoft.AspNetCore.Mvc.ApiExplorer;

namespace MacroMind.Api.Extensions;

internal static class AuthSetup
{
    internal const string Path = "/api/auth";

    public static void AddMacroMindAuth(this IServiceCollection services)
    {
        services.AddTransient<IApiDescriptionProvider, AuthRequestApiDescriptionProvider>();
        AddAuthOptions(services);
        services.AddAuthBearer();
        services.AddSubjectAuthorization();
        services.AddAuthCors();
        services.AddAuthRateLimiting();
    }

    public static void UseMacroMindAuth(this WebApplication app)
    {
        app.UseRouting();
        app.UseAuthOriginGuard();
        app.UseCors(AuthCorsPolicy.BrowserPolicy);
        app.UseRateLimiter();
        app.UseAuthentication();
        app.UseAuthorization();
    }

    private static void AddAuthOptions(IServiceCollection services) =>
        services.AddOptions<AuthOptions>().BindConfiguration("Auth")
            .Validate(AuthOptions.HasSafeKey, "Configure Auth:SigningKeyBase64 with a random base64 key of at least 32 bytes.")
            .Validate(o => AuthOptions.IsIdentifier(o.Issuer) && AuthOptions.IsIdentifier(o.Audience),
                "Configure exact Auth:Issuer and Auth:Audience values.")
            .Validate(o => o.AllowedOrigins.Length > 0 && o.AllowedOrigins.All(AuthOptions.IsExactOrigin),
                "Configure Auth:AllowedOrigins as exact HTTP(S) origins without paths or wildcards.")
            .ValidateOnStart();
}
