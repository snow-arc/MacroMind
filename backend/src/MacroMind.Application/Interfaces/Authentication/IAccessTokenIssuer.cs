namespace MacroMind.Application.Auth;

public interface IAccessTokenIssuer
{
    string Mint(AuthSubject subject);
}
