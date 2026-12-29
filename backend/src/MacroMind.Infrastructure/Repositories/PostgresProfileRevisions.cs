using System.Data;
using MacroMind.Application.Auth;
using MacroMind.Application.Profiles;
using MacroMind.Domain.Profiles;
using MacroMind.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Npgsql;

namespace MacroMind.Infrastructure.Profiles;

internal sealed class PostgresProfileRevisions(MacroMindDbContext db, TimeProvider clock) : IProfileRevisions
{
    public Task<ProfileRevision?> FindAsync(AuthSubject subject, DateOnly? asOf, CancellationToken cancellationToken) =>
        WithDeadlineAsync(token => LatestAsync(subject.UserId, asOf, token), cancellationToken);

    public Task<ProfileRevision?> PutAsync(AuthSubject subject, ProfileValues values,
        CancellationToken cancellationToken) =>
        WithDeadlineAsync(async token =>
        {
            await using var transaction = await db.Database.BeginTransactionAsync(IsolationLevel.ReadCommitted, token);
            // Serialize only this owner's writes, including the first one when no revision exists.
            var owners = await db.Database.SqlQuery<Guid>(
                $"""SELECT "Id" AS "Value" FROM "Users" WHERE "Id" = {subject.UserId} FOR NO KEY UPDATE""")
                .ToListAsync(token);
            if (owners.Count == 0)
                return null;

            var prior = await LatestAsync(subject.UserId, null, token);
            if (prior is not null && prior.HasSameValues(values))
                return prior;

            // PostgreSQL timestamps store microseconds; use identical precision for the PUT and later GET.
            var now = clock.GetUtcNow().UtcDateTime;
            now = now.AddTicks(-(now.Ticks % TimeSpan.TicksPerMicrosecond));
            var next = ProfileRevision.Next(subject.UserId, prior, values, now);
            db.ProfileRevisions.Add(next);
            await db.SaveChangesAsync(token);
            await transaction.CommitAsync(token);
            return next;
        }, cancellationToken);

    private Task<ProfileRevision?> LatestAsync(Guid ownerId, DateOnly? asOf, CancellationToken token)
    {
        var owned = db.ProfileRevisions.AsNoTracking().Where(row => row.OwnerId == ownerId);
        if (asOf is { } date)
            owned = owned.Where(row => row.EffectiveDate <= date);
        return owned.OrderByDescending(row => row.EffectiveDate).ThenByDescending(row => row.Revision)
            .FirstOrDefaultAsync(token);
    }

    private static async Task<T> WithDeadlineAsync<T>(Func<CancellationToken, Task<T>> action,
        CancellationToken requestAborted)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(requestAborted);
        deadline.CancelAfter(TimeSpan.FromSeconds(5));
        try
        {
            return await action(deadline.Token);
        }
        catch (OperationCanceledException) when (!requestAborted.IsCancellationRequested)
        {
            throw new ProfileStoreUnavailableException();
        }
        catch (Exception exception) when (exception is DbUpdateException or NpgsqlException or TimeoutException
            or InvalidOperationException or ArgumentException)
        {
            throw new ProfileStoreUnavailableException();
        }
    }
}
