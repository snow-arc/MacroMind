# Non-Functional Requirements

| Category | Requirement | How |
|---|---|---|
| Performance | API response < 400ms | DB indexes + Redis cache |
| Performance | AI scan < 6 seconds | Model loaded at startup, async inference |
| Security | All routes protected except /register and /login | Gateway middleware |
| Security | No raw SQL | SQLAlchemy ORM / Prisma |
| Security | Input validation on all endpoints | Pydantic (FastAPI), Joi (Node.js) |
| Scalability | Any service can be scaled independently | Docker replicas |
| Reliability | One service failure doesn't crash the system | Circuit Breaker |
| Environments | Strict dev / production separation | .env.development + .env.production |
| Observability | Structured logs across all services | Winston (Node) + Python logging |
