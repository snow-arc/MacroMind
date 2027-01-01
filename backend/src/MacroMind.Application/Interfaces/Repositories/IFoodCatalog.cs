using MacroMind.Application.Auth;
using MacroMind.Domain.Foods;

namespace MacroMind.Application.Foods;

public interface IFoodCatalog
{
    Task<IReadOnlyList<Food>> SearchAsync(AuthSubject subject, string? query, int offset, int limit,
        CancellationToken cancellationToken);
    Task<Food?> FindAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken);
    Task<Food?> FindByGtinAsync(AuthSubject subject, string gtin, CancellationToken cancellationToken);
    Task InsertAsync(Food food, CancellationToken cancellationToken);
    Task<bool> ReplaceAsync(AuthSubject subject, Food food, CancellationToken cancellationToken);
    Task<bool> DeleteAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken);
}
