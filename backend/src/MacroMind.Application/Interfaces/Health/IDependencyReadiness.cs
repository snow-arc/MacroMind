namespace MacroMind.Application.Interfaces.Health;

public interface IDependencyReadiness
{
    Task<bool> IsReadyAsync(CancellationToken cancellationToken);
}
