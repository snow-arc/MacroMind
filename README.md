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
root `compose.yaml` starts only PostgreSQL and Redis, not a full stack. The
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
Startup, liveness, OpenAPI and the current test suite do not require Docker,
PostgreSQL, Redis, or credentials:

```powershell
Set-Location backend
dotnet restore .\MacroMind.slnx
dotnet build .\MacroMind.slnx --no-restore
dotnet test .\MacroMind.slnx --no-build --no-restore
$env:ASPNETCORE_ENVIRONMENT = 'Development'
dotnet run --project .\src\MacroMind.Api --no-launch-profile -- --urls http://127.0.0.1:5080
```

From another terminal, check the running API:

```powershell
Invoke-RestMethod http://127.0.0.1:5080/api/health
Invoke-RestMethod http://127.0.0.1:5080/openapi/v1.json
```

`GET /api/health` returns HTTP 200 with `{"status":"Healthy"}` for API liveness.
`GET /api/health/ready` runs PostgreSQL `SELECT 1` and Redis `PING`; it returns
HTTP 200 `{"status":"Healthy"}` only if both succeed. Missing/invalid
configuration, unavailable dependencies, or a probe exceeding the three-second
readiness deadline return HTTP 503 `{"status":"Unhealthy"}`, with no diagnostic
details. `GET /openapi/v1.json` returns the OpenAPI document in Development
only; other environments return 404.

### Optional local PostgreSQL and Redis

From the repository root, copy `.env.example` to `.env` if you don't already
have one. Add or update `MACROMIND_POSTGRES_PASSWORD` in `.env` with a private local
development password. Do not commit `.env`. The `macromind-backend` Compose
project uses its own network and named volumes. Its host ports default to
`127.0.0.1:15432` (PostgreSQL) and `127.0.0.1:16379` (Redis); the corresponding
`MACROMIND_POSTGRES_PORT` and `MACROMIND_REDIS_PORT` settings can override them.
This configuration is for local development only.

Validate the Compose file without starting services:

```powershell
docker compose --env-file .env config --quiet
```

When ready to start these services, run the following from the repository root.
After PostgreSQL initializes, enter the local password at the `psql` prompt;
expect `SELECT 1` to return `1` and Redis to return `PONG`.

```powershell
docker compose --env-file .env up -d postgres redis
docker compose --env-file .env exec postgres psql -h 127.0.0.1 -U macromind_backend -d macromind_backend -W -c 'SELECT 1;'
docker compose --env-file .env exec redis redis-cli ping
```

Set these variables in the host API process's environment (restart it after
changing them). The API does not load Compose's `.env` file.

| Environment variable | Local format |
|---|---|
| `ConnectionStrings__MacroMind` | `Host=127.0.0.1;Port=15432;Database=macromind_backend;Username=macromind_backend;Password=<local development password>` |
| `Redis__ConnectionString` | `127.0.0.1:16379` (configuration key `Redis:ConnectionString`, StackExchange.Redis format) |

If you override the Compose ports, use the new host ports here. Supply passwords
privately. The app neither creates a schema nor connects to dependencies on
startup. Once the API is running with both dependencies configured, check it
with `Invoke-RestMethod http://127.0.0.1:5080/api/health/ready`. If either is
unavailable, `curl.exe -i http://127.0.0.1:5080/api/health/ready` shows the
503 status and JSON body.

### EF Core migrations (first migration deferred)

There are no business tables or migrations in MM-001. In MM-002/A06, after the
real user entities are mapped, install `dotnet-ef` and add the EF Core design
package to the API startup project (keep both versions aligned with the
solution's EF Core packages). Run from `backend/`, with the database connection
set in the process environment and pointing to a disposable local database:

```powershell
dotnet tool install --global dotnet-ef --version 10.0.0
dotnet add .\src\MacroMind.Api\MacroMind.Api.csproj package Microsoft.EntityFrameworkCore.Design --version 10.0.0
dotnet ef migrations add InitialUserSchema --project .\src\MacroMind.Infrastructure --startup-project .\src\MacroMind.Api --context MacroMindDbContext --output-dir Persistence/Migrations
dotnet ef database update --project .\src\MacroMind.Infrastructure --startup-project .\src\MacroMind.Api --context MacroMindDbContext
```

Review the generated migration before applying it; use `dotnet tool update`
instead of `install` if the global tool is already installed. Migration tooling
and the first migration are not required to build or run MM-001.
