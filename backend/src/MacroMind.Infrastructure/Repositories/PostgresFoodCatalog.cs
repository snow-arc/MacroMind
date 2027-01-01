using MacroMind.Application.Auth;
using MacroMind.Application.Foods;
using MacroMind.Domain.Foods;
using MacroMind.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Npgsql;
using NpgsqlTypes;

namespace MacroMind.Infrastructure.Foods;

internal sealed class PostgresFoodCatalog(MacroMindDbContext db) : IFoodCatalog
{
    public Task<IReadOnlyList<Food>> SearchAsync(AuthSubject subject, string? query, int offset, int limit,
        CancellationToken cancellationToken) =>
        WithDeadlineAsync<IReadOnlyList<Food>>(async token =>
        {
            var rows = Visible(subject);
            if (query is not null)
                rows = rows.Where(row => EF.Property<NpgsqlTsVector>(row, FoodConfiguration.SearchVector)
                    .Matches(EF.Functions.PlainToTsQuery("pg_catalog.simple", query)));

            return await rows.OrderBy(row => row.Name).ThenBy(row => row.Id)
                .Skip(offset).Take(limit).ToListAsync(token);
        }, cancellationToken);

    public Task<Food?> FindAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken) =>
        WithDeadlineAsync(token => Visible(subject).FirstOrDefaultAsync(row => row.Id == id, token),
            cancellationToken);

    public Task<Food?> FindByGtinAsync(AuthSubject subject, string gtin, CancellationToken cancellationToken) =>
        WithDeadlineAsync(token => Visible(subject).Where(row => row.Gtin == gtin)
            // Prefer the caller's custom row, never some other owner's row.
            .OrderByDescending(row => row.OwnerId != null).FirstOrDefaultAsync(token), cancellationToken);

    public Task InsertAsync(Food food, CancellationToken cancellationToken) =>
        WithDeadlineAsync(async token =>
        {
            db.Foods.Add(food);
            return await db.SaveChangesAsync(token);
        }, cancellationToken, canConflict: true);

    public Task<bool> ReplaceAsync(AuthSubject subject, Food food, CancellationToken cancellationToken) =>
        WithDeadlineAsync(async token => await Owned(subject, food.Id).ExecuteUpdateAsync(setters => setters
            .SetProperty(row => row.Name, food.Name)
            .SetProperty(row => row.Brand, food.Brand)
            .SetProperty(row => row.Gtin, food.Gtin)
            .SetProperty(row => row.EnergyKcal, food.EnergyKcal)
            .SetProperty(row => row.ProteinG, food.ProteinG)
            .SetProperty(row => row.CarbohydrateG, food.CarbohydrateG)
            .SetProperty(row => row.FatG, food.FatG)
            .SetProperty(row => row.CarbohydrateBasis, food.CarbohydrateBasis)
            .SetProperty(row => row.FiberG, food.FiberG)
            .SetProperty(row => row.SugarsG, food.SugarsG)
            .SetProperty(row => row.SodiumMg, food.SodiumMg), token) != 0, cancellationToken, canConflict: true);

    public Task<bool> DeleteAsync(AuthSubject subject, Guid id, CancellationToken cancellationToken) =>
        WithDeadlineAsync(async token => await Owned(subject, id).ExecuteDeleteAsync(token) != 0,
            cancellationToken);

    private IQueryable<Food> Visible(AuthSubject subject) =>
        db.Foods.AsNoTracking().Where(row => row.OwnerId == null || row.OwnerId == subject.UserId);

    private IQueryable<Food> Owned(AuthSubject subject, Guid id) =>
        db.Foods.Where(row => row.Id == id && row.OwnerId == subject.UserId);

    private static async Task<T> WithDeadlineAsync<T>(Func<CancellationToken, Task<T>> action,
        CancellationToken requestAborted, bool canConflict = false)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(requestAborted);
        deadline.CancelAfter(TimeSpan.FromSeconds(5));
        try
        {
            return await action(deadline.Token);
        }
        catch (Exception exception) when (canConflict && IsCustomGtinConflict(exception))
        {
            throw new CustomGtinConflictException();
        }
        catch (OperationCanceledException) when (!requestAborted.IsCancellationRequested)
        {
            throw new FoodStoreUnavailableException();
        }
        catch (Exception exception) when (exception is DbUpdateException or NpgsqlException or TimeoutException
            or InvalidOperationException or ArgumentException)
        {
            requestAborted.ThrowIfCancellationRequested();
            throw new FoodStoreUnavailableException();
        }
    }

    private static bool IsCustomGtinConflict(Exception exception) =>
        (exception is DbUpdateException update ? update.InnerException : exception) is PostgresException
        {
            SqlState: PostgresErrorCodes.UniqueViolation,
            TableName: FoodConfiguration.Table,
            ConstraintName: FoodConfiguration.CustomGtinIndex
        };
}
