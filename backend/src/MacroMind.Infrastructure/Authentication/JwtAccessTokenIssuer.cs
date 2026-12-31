using MacroMind.Application.Auth;
using MacroMind.Infrastructure.Options;
using Microsoft.Extensions.Options;
using Microsoft.IdentityModel.JsonWebTokens;
using Microsoft.IdentityModel.Tokens;

namespace MacroMind.Infrastructure.Auth;

internal sealed class JwtAccessTokenIssuer(IOptions<AuthOptions> settings) : IAccessTokenIssuer
{
    private readonly AuthOptions _settings = settings.Value;
    private readonly SigningCredentials _signing = new(new SymmetricSecurityKey(settings.Value.DecodeKey()),
        SecurityAlgorithms.HmacSha256);

    public string Mint(AuthSubject subject)
    {
        var now = DateTimeOffset.FromUnixTimeSeconds(DateTimeOffset.UtcNow.ToUnixTimeSeconds()).UtcDateTime;
        return new JsonWebTokenHandler().CreateToken(new SecurityTokenDescriptor
        {
            Issuer = _settings.Issuer,
            Audience = _settings.Audience,
            IssuedAt = now,
            NotBefore = now,
            Expires = now.AddSeconds(900),
            Claims = new Dictionary<string, object>
            {
                ["sub"] = subject.UserId.ToString("N"),
                ["sid"] = subject.SessionId.ToString("N"),
                ["jti"] = Guid.NewGuid().ToString("N")
            },
            SigningCredentials = _signing
        });
    }
}
