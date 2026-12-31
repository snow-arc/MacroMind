using MacroMind.Application.Auth;
using MacroMind.Domain.Auth;
using MacroMind.Infrastructure.Persistence;
using Microsoft.EntityFrameworkCore;
using Npgsql;

namespace MacroMind.Infrastructure.Auth;

internal sealed class PostgresUserAccounts(MacroMindDbContext db) : IUserAccounts
{
    public Task<bool> TryAddAsync(UserAccount user, CancellationToken cancellationToken) =>
        WithDeadlineAsync(async token =>
        {
            db.Users.Add(user);
            try
            {
                await db.SaveChangesAsync(token);
                return true;
            }
            catch (DbUpdateException exception) when (exception.InnerException is PostgresException
            {
                SqlState: PostgresErrorCodes.UniqueViolation,
                ConstraintName: MacroMindDbContext.NormalizedEmailIndex
            })
            {
                return false;
            }
        }, cancellationToken);

    public Task<UserAccount?> FindByEmailAsync(string normalizedEmail, CancellationToken cancellationToken) =>
        WithDeadlineAsync(token => db.Users.AsNoTracking()
            .SingleOrDefaultAsync(user => user.NormalizedEmail == normalizedEmail, token), cancellationToken);

    public Task<UserIdentity?> FindIdentityAsync(Guid id, CancellationToken cancellationToken) =>
        WithDeadlineAsync(token => db.Users.AsNoTracking().Where(user => user.Id == id)
            .Select(user => new UserIdentity(user.Id, user.Name, user.Email))
            .SingleOrDefaultAsync(token), cancellationToken);

    private static async Task<T> WithDeadlineAsync<T>(Func<CancellationToken, Task<T>> action,
        CancellationToken cancellationToken)
    {
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        deadline.CancelAfter(TimeSpan.FromSeconds(5));
        try
        {
            return await action(deadline.Token);
        }
        catch (OperationCanceledException) when (!cancellationToken.IsCancellationRequested)
        {
            throw new AuthDependencyUnavailableException();
        }
        catch (Exception exception) when (exception is DbUpdateException or NpgsqlException or TimeoutException
            or InvalidOperationException or ArgumentException)
        {
            throw new AuthDependencyUnavailableException();
        }
    }
}
