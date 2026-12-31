using System.Security.Claims;
using MacroMind.Application.Auth;
using Microsoft.AspNetCore.Authentication.JwtBearer;

namespace MacroMind.Api.Auth;

public static class SubjectAuthorization
{
    // Require this policy, then scope resource queries to the validated subject's UserId.
    public const string Policy = "AuthSubject";

    internal static void AddSubjectAuthorization(this IServiceCollection services) =>
        services.AddAuthorizationBuilder().AddPolicy(Policy, policy =>
            policy.AddAuthenticationSchemes(JwtBearerDefaults.AuthenticationScheme)
                .RequireAuthenticatedUser().RequireAssertion(context => context.User.TryGetSubject(out _)));

    public static bool TryGetSubject(this ClaimsPrincipal? principal, out AuthSubject subject)
    {
        subject = default;
        if (principal?.Identity?.IsAuthenticated != true ||
            !Guid.TryParseExact(principal.FindFirstValue("sub"), "N", out var userId) || userId == Guid.Empty ||
            !Guid.TryParseExact(principal.FindFirstValue("sid"), "N", out var sessionId) || sessionId == Guid.Empty)
            return false;

        subject = new AuthSubject(userId, sessionId);
        return true;
    }
}
