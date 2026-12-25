# MacroMind

AI-powered nutrition and calorie tracking app.

**Team:** Ahmad Alqahwaji · Qais Hatahet · Muhammad Alqasarwa  
**Supervisor:** Dr. Farah Alshunik | AI491 — 2025/2026

---

## Stack

| Layer | Tech |
|---|---|
| Frontend | React 18 + Vite + Tailwind |
| Gateway | Node.js + Express |
| Auth Service | Node.js + Express + JWT |
| Core Service | FastAPI (Python) |
| AI Service | Python + PyTorch (EfficientNet-B3) |
| Database | PostgreSQL + Redis |
| Containers | Docker + Docker Compose |

## Quick Start

Follow the [.NET Backend Foundation](#net-backend-foundation) steps to build and
run the API at `http://127.0.0.1:5080`. Docker is not required for this quick start.

### Legacy frontend and AI full-stack setup

The following commands apply only to a separate legacy full-stack Compose
configuration, where the frontend was served at `http://localhost:3000`:

```bash
cp .env.example .env
docker compose up
```

Do not use those commands with this branch's root `compose.yaml` to launch the
app. It starts only PostgreSQL and Redis, not the frontend, AI service, or .NET API.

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
The API and its tests do not need Docker, PostgreSQL, Redis, or credentials:

```powershell
Set-Location backend
dotnet build .\MacroMind.slnx
dotnet test .\MacroMind.slnx --no-build
$env:ASPNETCORE_ENVIRONMENT = 'Development'
dotnet run --project .\src\MacroMind.Api --no-launch-profile -- --urls http://127.0.0.1:5080
```

From another terminal, check the running API:

```powershell
Invoke-RestMethod http://127.0.0.1:5080/api/health
Invoke-RestMethod http://127.0.0.1:5080/openapi/v1.json
```

`GET /api/health` returns HTTP 200 with `{"status":"Healthy"}`. It checks
API liveness, not database or cache readiness. `GET /openapi/v1.json` returns
the OpenAPI document in Development only; other environments return 404.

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

To configure EF Core for a host-based API process that uses the database, set
`ConnectionStrings__MacroMind` in that process's environment using this format:

```text
Host=127.0.0.1;Port=15432;Database=macromind_backend;Username=macromind_backend;Password=<local development password>
```

Use the configured PostgreSQL port and supply the password privately. The API
does not load Compose's `.env` file. There are no business tables or migrations
yet; the app neither creates a schema nor opens database or Redis connections
on startup.
