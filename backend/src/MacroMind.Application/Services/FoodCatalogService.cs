using MacroMind.Application.Auth;
using MacroMind.Domain.Foods;

namespace MacroMind.Application.Foods;

public sealed class FoodCatalogService(IFoodCatalog catalog)
{
    public async Task<FoodPage> SearchAsync(AuthSubject subject, string? query, int page, int pageSize,
        CancellationToken cancellationToken)
    {
        var rows = await catalog.SearchAsync(subject, query, (page - 1) * pageSize, pageSize + 1,
            cancellationToken);
        return new FoodPage(rows.Take(pageSize).ToArray(), page, pageSize, rows.Count > pageSize);
    }

    public Task<Food?> FindAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken) =>
        catalog.FindAsync(subject, id, cancellationToken);

    public Task<Food?> FindByGtinAsync(AuthSubject subject, string gtin, CancellationToken cancellationToken) =>
        catalog.FindByGtinAsync(subject, gtin, cancellationToken);

    public async Task<Food> CreateAsync(AuthSubject subject, FoodValues values, CancellationToken cancellationToken)
    {
        var food = Food.Custom(subject.UserId, Guid.NewGuid(), values);
        await catalog.InsertAsync(food, cancellationToken);
        return food;
    }

    public async Task<Food?> ReplaceAsync(AuthSubject subject, Guid id, FoodValues values,
        CancellationToken cancellationToken)
    {
        var food = Food.Custom(subject.UserId, id, values);
        return await catalog.ReplaceAsync(subject, food, cancellationToken) ? food : null;
    }

    public Task<bool> DeleteAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken) =>
        catalog.DeleteAsync(subject, id, cancellationToken);
}
