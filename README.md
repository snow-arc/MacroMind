# MacroMind

AI-powered nutrition and calorie tracking app.

**Team:** Ahmad Alqahwaji · Qais Hatahet · Muhammad Alqasarwa  
**Supervisor:** Dr. Farah Alshunik | AI491 — 2025/2026

---

## Stack

| Layer | Tech |
|---|---|
| Frontend (separate branch) | React 18 + Vite + Tailwind |
| Backend foundation (`backend/`) | ASP.NET Core / .NET 10 modular monolith + EF Core / Npgsql |
| AI inference (separate service and branch) | Python + FastAPI + PyTorch |
| Database | PostgreSQL + Redis |
| Containers | Docker + Docker Compose |

## Quick Start

Follow the [.NET Backend Foundation](#net-backend-foundation) steps to build and
run the API at `http://127.0.0.1:5080`. Docker is not required for this quick start.

The legacy Node.js gateway and auth service and Python core service directories
remain in the repository but are not part of the .NET foundation. This branch's
root `compose.yaml` starts only PostgreSQL, general Redis and dedicated auth
Redis, not a full stack. The
.NET API runs on the host; the React frontend and Python AI are maintained
separately and are not integrated with this foundation yet. See the
[contract map](docs/api/contract-map.md) for observed interfaces and open questions.

## Branch Strategy

```
main        → production only
develop     → integration
feature/*   → one feature per branch
```

## Team

| Member | Focus |
|---|---|
| Ahmad | AI Service + Gateway + Infrastructure |
| Qais | Auth Service + Core Service + Database |
| Muhammad | Frontend + Project Management |

## .NET Backend Foundation

Use the .NET 10 SDK (10.0.400 or a compatible later .NET 10 SDK) from `backend/`.
Startup, liveness, Swagger UI, OpenAPI and the solution's test suite do not require Docker,
PostgreSQL or Redis. The running API requires valid auth settings at startup;
the solution tests supply synthetic settings in their host factories.

```powershell
Set-Location backend
dotnet restore .\MacroMind.slnx
dotnet build .\MacroMind.slnx --no-restore
dotnet test .\MacroMind.slnx --no-build --no-restore
$env:ASPNETCORE_ENVIRONMENT = 'Development'
$key = New-Object byte[] 32
$rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($key)
$rng.Dispose()
$env:Auth__SigningKeyBase64 = [Convert]::ToBase64String($key)
Remove-Variable key
$env:Auth__Issuer = 'macromind-local'
$env:Auth__Audience = 'macromind-local-api'
$env:Auth__AllowedOrigins__0 = 'http://localhost:5173'
dotnet run --project .\src\MacroMind.Api --no-launch-profile -- --urls http://127.0.0.1:5080
```

From another terminal, check the running API:

```powershell
Invoke-RestMethod http://127.0.0.1:5080/api/health
Invoke-RestMethod http://127.0.0.1:5080/openapi/v1.json
```

`GET /api/health` returns HTTP 200 with `{"status":"Healthy"}` for API liveness.
`GET /api/health/ready` checks PostgreSQL (`SELECT 1`), general Redis (`PING`)
and the dedicated volatile auth Redis concurrently; it returns HTTP 200
`{"status":"Healthy"}` only if all three succeed. Missing/invalid
configuration, unavailable dependencies, or a probe exceeding the three-second
readiness deadline return HTTP 503 `{"status":"Unhealthy"}`, with no diagnostic
details. In Development, open [Swagger UI](http://127.0.0.1:5080/swagger/index.html)
to browse the API and try the health endpoints. The UI uses bundled assets and
reads the existing OpenAPI document at `/openapi/v1.json`. The UI, its assets,
and the OpenAPI document are public in Development only; other environments
return 404. The UI does not change API authentication requirements.

### Optional local PostgreSQL and Redis instances

From the repository root, copy `.env.example` to `.env` if you don't already
have one. Add or update `MACROMIND_POSTGRES_PASSWORD` in `.env` with a private local
development password. Do not commit `.env`. The `macromind-backend` Compose
project uses its own network and named PostgreSQL/general Redis volumes. Its
local development ports are:

| Service | Default host address | Compose override |
|---|---|---|
| PostgreSQL | `127.0.0.1:15432` | `MACROMIND_POSTGRES_PORT` |
| General Redis | `127.0.0.1:16379` | `MACROMIND_REDIS_PORT` |
| Auth Redis | `127.0.0.1:16380` | `MACROMIND_AUTH_REDIS_PORT` |

General Redis is persisted and is **not** used for authentication sessions.
Auth Redis starts with an empty `tmpfs` data directory and no scheduled RDB
saves or AOF. Restarting it invalidates every session; users must log in again.

Validate the Compose file without starting services:

```powershell
docker compose --env-file .env config --quiet
```

When ready to start these services, run the following from the repository root.
After PostgreSQL initializes, enter the local password at the `psql` prompt;
expect `SELECT 1` to return `1` and each Redis service to return `PONG`.

```powershell
docker compose --env-file .env up -d postgres redis auth-redis
if ($LASTEXITCODE -ne 0) { throw "Local services did not start (exit $LASTEXITCODE)." }
docker compose --env-file .env exec postgres psql -h 127.0.0.1 -U macromind_backend -d macromind_backend -W -c 'SELECT 1;'
if ($LASTEXITCODE -ne 0) { throw "PostgreSQL smoke query failed (exit $LASTEXITCODE)." }
docker compose --env-file .env exec redis redis-cli ping
if ($LASTEXITCODE -ne 0) { throw "General Redis ping failed (exit $LASTEXITCODE)." }
docker compose --env-file .env exec auth-redis redis-cli ping
if ($LASTEXITCODE -ne 0) { throw "Auth Redis ping failed (exit $LASTEXITCODE)." }
```

Set these variables in the host API process's environment (restart it after
changing them). The API does not load Compose's `.env` file.

| Environment variable | Local format |
|---|---|
| `ConnectionStrings__MacroMind` | `Host=127.0.0.1;Port=15432;Database=macromind_backend;Username=macromind_backend;Password=<local development password>` |
| `Redis__ConnectionString` | `127.0.0.1:16379` (general Redis only, StackExchange.Redis format) |
| `AuthRedis__ConnectionString` | `127.0.0.1:16380` (dedicated auth Redis only, no fallback) |

If you override the Compose ports, use the new host ports here. Use the IPv4
loopback address for local Compose listeners. Supply passwords privately.
For an external auth store, use a **dedicated, direct, standalone Redis 7+
primary** with no replicas/failover, Sentinel, cluster, proxy or shared general
Redis. Disable AOF and RDB saves (`appendonly no`, empty `save`), use an initially
empty volatile data directory at every launch, and never restore snapshots,
enable replication or run manual saves. The app checks topology and persistence
settings (`INFO`, `CONFIG GET save`) but cannot prove that an external server
never loaded old data or that DNS aliases are separate hosts. Enforce these
constraints in the deployment, and restrict network access and commands to
trusted clients (use TLS for remote connections). Do not point auth at a
managed service that cannot meet the empty-on-restart contract.

PostgreSQL server logs are separate from the API's Npgsql/EF logs. Local
Compose uses `log_error_verbosity=terse` to omit duplicate-key `DETAIL`,
disables statement and duration-based statement logging (including sampling),
sets `log_min_error_statement=panic` to suppress SQL on ordinary errors, and
disables bind parameter logging, including on errors. Use equivalent settings
on deployed PostgreSQL and audit logging extensions/sinks for sensitive data.
These settings are not a guarantee that every server message is redacted:
for example, PostgreSQL can still log statements on `PANIC`, and messages
from extensions or application-defined errors need their own review.

The app neither creates a schema nor connects to dependencies on
startup. Once the API is running with all three dependencies configured, check it
with `Invoke-RestMethod http://127.0.0.1:5080/api/health/ready`. If any is
unavailable, `curl.exe -i http://127.0.0.1:5080/api/health/ready` shows the
503 status and JSON body.

### Auth configuration and API

| Environment variable | Requirement |
|---|---|
| `Auth__SigningKeyBase64` | Base64 of at least 32 cryptographically random bytes; no default. Keep it private and stable across restarts in a deployment. |
| `Auth__Issuer`, `Auth__Audience` | Required exact nonblank JWT identifiers. |
| `Auth__AllowedOrigins__0`, `Auth__AllowedOrigins__1`, … | One or more exact browser origins, including scheme and non-default port when applicable; no paths, trailing slash or wildcard. |

Use HTTPS outside local development and store production secrets outside source
control. See the [auth contract](docs/api/contract-map.md#mm-002-authentication-contract)
for routes, statuses, session behavior and client storage risks.

### Profile revisions (MM-003)

The [profile contract](docs/api/contract-map.md#mm-003-profile-contract) is
backend-only: authenticated users can replace their own profile or read their
current or date-qualified revision. A changed PUT appends history; an identical
PUT returns the existing revision without advancing timestamps or dates. The
server stores the UTC instant and the date in the submitted IANA time zone.
The effective date never moves backward across a time zone change. Unknown lean
mass stays null; a later measurement does not fill old revisions.

Calorie targets are explicitly unavailable (`policyNotApproved`, `kcal: null`)
until an eligibility and safety policy is approved. Goal preferences are not
recommendations. The internal synthetic-only formula has no runtime callers
or activity-factor mapping and never receives a user's profile. It retains
decimal precision through BMR, TDEE and the synthetic goal adjustment, then
rounds once to a whole kcal, midpoint away from zero.

From `backend/`, run the profile-only offline checks and (separately) the
standalone persistence suite:

```powershell
dotnet test tests/IntegrationTests/IntegrationTests.csproj --filter 'FullyQualifiedName~Profile'
dotnet test tests/AuthIntegrationTests/AuthIntegrationTests.csproj --filter 'FullyQualifiedName~ProfilePersistenceTests'
```

The standalone suite is not in the solution. Before running it, an operator
must provision a disposable PostgreSQL database, general Redis and a separate
volatile auth Redis, apply both migrations to that database, and provide
`MM002_TEST_POSTGRES`, `MM002_TEST_REDIS` and `MM002_TEST_AUTH_REDIS` pointing
only to those resources. Use synthetic accounts and keep connection strings
out of logs. Do not run the standalone suite against shared services.

### EF Core migrations

`InitialUserSchema` creates `Users` and a unique index on `NormalizedEmail`.
`AddProfileRevisions` only adds `ProfileRevisions` with an owner/revision key,
a foreign key to `Users`, and an index for as-of reads; it does not backfill or
modify existing users. Rolling it back drops profile history.
Run from `backend/`; set `ConnectionStrings__MacroMind` to the intended
database (use a dedicated disposable database for verification). Apply the
checked-in migration explicitly rather than creating the schema at startup:

```powershell
dotnet tool restore
if ($LASTEXITCODE -ne 0) { throw "EF tool restore failed (exit $LASTEXITCODE)." }
dotnet ef database update --project .\src\MacroMind.Infrastructure --startup-project .\src\MacroMind.Api --context MacroMindDbContext
if ($LASTEXITCODE -ne 0) { throw "Database migration failed (exit $LASTEXITCODE)." }
```

The local manifest pins `dotnet-ef` to the solution's EF Core version. EF tracks
applied migrations; repeating `database update` is the verification step for
an already migrated database.

To review the additive SQL without connecting to a database, run from `backend/`:

```powershell
dotnet ef migrations script InitialUserSchema AddProfileRevisions --project src/MacroMind.Infrastructure --startup-project src/MacroMind.Api --context MacroMindDbContext
```

The standalone auth suite is outside `MacroMind.slnx` so solution CI remains
Docker-free.

### Standalone integration CI

Backend CI has two separate jobs: the unchanged Docker-free solution job and a
standalone integration job on a disposable Ubuntu runner. The standalone job
requires a working runner-side `psql` client. Within one 60-second readiness
budget, the published PostgreSQL endpoint used by EF and the tests must accept
`SELECT 1` with the fixture password and explicitly reject a wrong password,
and both Redis services must return `PONG`. Only then does the job apply the
checked-in migrations once and run the unfiltered standalone suite. It requires
a zero test exit and exactly one fresh TRX with a positive, all-passing count
(no skips). The prior 21/21 baseline is comparison evidence, not a gate. Hosted
verification of both jobs and cleanup for this candidate: **NOT RUN**.

The standalone job masks synthetic credentials, the PostgreSQL connection
string, and both Redis endpoints before use. Steps read the generated private
settings directly rather than sharing them through `GITHUB_ENV`. The job reports
only stage outcomes, the test exit code, and numerical TRX counts. It does not
print or upload raw PostgreSQL, Compose, EF, or test logs, fixture settings, or
TRX files. Cleanup is scheduled with `always()`, but cannot be guaranteed on
forced cancellation or runner loss. It reports failures, verifies no
containers, volumes, or networks remain for the exact job-attempt project, and
removes private temporary files. It does not prune.

**Negative control (design only; NOT RUN):** With operator approval, use an
isolated disposable Linux runner and the same reviewed readiness and cleanup
commands. Withhold `auth-redis` from the initial Compose startup while starting
PostgreSQL and general Redis normally; don't start then stop auth Redis or add
a permanent workflow switch. Confirm auth Redis was never started for that
project. Record startup success, `SELECT 1` with the correct password and
authentication rejection with the wrong password at the published PostgreSQL
endpoint, then general Redis `PONG`. Require the expected readiness failure
within the shared budget while waiting for auth Redis, migrations and tests
**NOT RUN**, and successful cleanup with no containers, volumes, networks, or
private files remaining for the exact project. Do not publish an intentionally
broken workflow.

### Disposable auth verification fixture

Use a fresh PowerShell session at the repository root. Choose **unused** local
ports (including a separate port for the optional API below). Use only this
fixture, not any shared/dev service or original `.env`. The unique project name
isolates volumes and containers. Wait for PostgreSQL to accept connections
before running migrations.

```powershell
$project = 'mm002-check-' + [Guid]::NewGuid().ToString('N').Substring(0, 10)
$fixture = @('--env-file', '.env.example', '--project-name', $project)
$env:MACROMIND_POSTGRES_PORT = '25432'  # pick free ports
$env:MACROMIND_REDIS_PORT = '26379'
$env:MACROMIND_AUTH_REDIS_PORT = '26380'
$env:MACROMIND_POSTGRES_PASSWORD = 'synthetic-' + [Guid]::NewGuid().ToString('N')
docker compose @fixture up -d postgres redis auth-redis
if ($LASTEXITCODE -ne 0) { throw "Fixture startup failed (exit $LASTEXITCODE)." }
docker compose @fixture exec -T postgres pg_isready -U macromind_backend -d macromind_backend
if ($LASTEXITCODE -ne 0) { throw "Fixture PostgreSQL is not ready (exit $LASTEXITCODE). Wait and rerun this readiness check before continuing." }
$env:MM002_TEST_POSTGRES = "Host=127.0.0.1;Port=$env:MACROMIND_POSTGRES_PORT;Database=macromind_backend;Username=macromind_backend;Password=$env:MACROMIND_POSTGRES_PASSWORD"
$env:MM002_TEST_AUTH_REDIS = "127.0.0.1:$env:MACROMIND_AUTH_REDIS_PORT"
$env:ConnectionStrings__MacroMind = $env:MM002_TEST_POSTGRES
$env:Redis__ConnectionString = "127.0.0.1:$env:MACROMIND_REDIS_PORT"
$env:AuthRedis__ConnectionString = $env:MM002_TEST_AUTH_REDIS
Push-Location backend
try {
    dotnet tool restore
    if ($LASTEXITCODE -ne 0) { throw "EF tool restore failed (exit $LASTEXITCODE)." }
    $migration = @('--project', 'src/MacroMind.Infrastructure', '--startup-project', 'src/MacroMind.Api', '--context', 'MacroMindDbContext')
    dotnet ef database update @migration
    if ($LASTEXITCODE -ne 0) { throw "Initial fixture migration failed (exit $LASTEXITCODE)." }
    dotnet test tests/AuthIntegrationTests/AuthIntegrationTests.csproj
    if ($LASTEXITCODE -ne 0) { throw "Standalone auth suite failed (exit $LASTEXITCODE)." }
} finally {
    Pop-Location
}
```

After the auth tests insert synthetic accounts, record a count and fingerprint,
reapply the same migration, and compare:

```powershell
$fingerprint = 'SELECT count(*), md5(string_agg(row_to_json(u)::text, ''|'' ORDER BY "Id")) FROM "Users" u;'
$before = $fingerprint | docker compose @fixture exec -T postgres psql -XAt -v ON_ERROR_STOP=1 -U macromind_backend -d macromind_backend
if ($LASTEXITCODE -ne 0) { throw "Pre-migration fingerprint query failed (exit $LASTEXITCODE)." }
Push-Location backend
try {
    dotnet ef database update @migration
    if ($LASTEXITCODE -ne 0) { throw "Fixture migration reapply failed (exit $LASTEXITCODE)." }
} finally {
    Pop-Location
}
$after = $fingerprint | docker compose @fixture exec -T postgres psql -XAt -v ON_ERROR_STOP=1 -U macromind_backend -d macromind_backend
if ($LASTEXITCODE -ne 0) { throw "Post-migration fingerprint query failed (exit $LASTEXITCODE)." }
if (!$before -or $before -like '0|*' -or $before -ne $after) { throw 'Fixture rows were not retained.' }
```

The concurrent registration test checks duplicate normalized email rejection
through the API. To check the database constraint independently, run the
following fixture command. It must succeed without inserting a
row, proving that only the named normalized-email index rejected the duplicate.

```powershell
@'
DO $check$
DECLARE rejected_by text;
BEGIN
    INSERT INTO "Users" ("Id", "Name", "Email", "NormalizedEmail", "PasswordHash")
    SELECT gen_random_uuid(), "Name", "Email", "NormalizedEmail", "PasswordHash" FROM "Users" LIMIT 1;
    RAISE EXCEPTION 'Expected a duplicate to be rejected';
EXCEPTION WHEN unique_violation THEN
    GET STACKED DIAGNOSTICS rejected_by = CONSTRAINT_NAME;
    IF rejected_by IS DISTINCT FROM 'IX_Users_NormalizedEmail' THEN RAISE; END IF;
END $check$;
'@ | docker compose @fixture exec -T postgres psql -XAt -v ON_ERROR_STOP=1 -U macromind_backend -d macromind_backend
if ($LASTEXITCODE -ne 0) { throw "Database uniqueness check failed (exit $LASTEXITCODE)." }
```

**Privacy and at-rest checks (synthetic fixture only):**

- Attempt a duplicate registration with a trimmed/case-variant email and require
  `409`. Capture the response body, API logs and PostgreSQL logs without printing
  them. Require the normalized-email constraint error in the PostgreSQL log so
  an empty capture cannot pass. Check all captures in memory for the synthetic
  email (including its normalized form), password and stored hash; report only
  pass/fail. Capture fixture server logs with:

  ```powershell
  $pgLog = docker compose @fixture logs --no-color postgres 2>&1
  if ($LASTEXITCODE -ne 0) { throw "PostgreSQL log capture failed (exit $LASTEXITCODE)." }
  ```

- Check that the test account's PostgreSQL password value is a bcrypt hash with
  cost at least 12, not the raw synthetic password. Compare in memory; do not
  print the row, hash or password.
- For a fresh login, inspect only its session in dedicated auth Redis. Verify
  the stored state contains user binding and the SHA-256 digest of the refresh
  token, not the raw token. Check that the initial TTL is near 604800 seconds
  (allow for elapsed time). After rotation verify that the digest changes and
  Redis `PEXPIRETIME` is unchanged, not extended by another seven days. Keep
  token and digest comparisons in memory; do not print credentials or hashes.

For live outage/recovery verification, set the synthetic `Auth__*` values as
in Quick Start and launch the API with the fixture settings above on a separate
free loopback port. Register and log in a synthetic account; verify readiness
and `/api/auth/me` return `200`. Keep two separate login sessions: log out
session A and rotate session B, retaining the spent refresh token as well as
its replacement. Verify A's bearer and refresh token and B's spent refresh
token are rejected before restart.
Then stop fixture auth Redis while the API stays up:

```powershell
docker compose @fixture stop auth-redis
if ($LASTEXITCODE -ne 0) { throw "Fixture auth Redis stop failed (exit $LASTEXITCODE)." }
```

Readiness must return `503`; `/me` with B's bearer must return `401`, refresh
with B's current token must fail (not `200`), and logout must not return `204`.
Then start the same fixture service:

```powershell
docker compose @fixture start auth-redis
if ($LASTEXITCODE -ne 0) { throw "Fixture auth Redis restart failed (exit $LASTEXITCODE)." }
```

Wait for readiness to recover: neither old session, including B's formerly active credentials or
spent token, may work. Fresh login must succeed. Keep credential values out of
console output and logs.

Stop the fixture API and, from the repository root with the **same unique**
`$fixture` arguments, remove only this fixture and its volumes. Do not run
this against the normal local project.

```powershell
docker compose @fixture down -v
if ($LASTEXITCODE -ne 0) { throw "Fixture cleanup failed (exit $LASTEXITCODE)." }
```
