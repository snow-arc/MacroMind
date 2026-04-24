# Architecture Diagram

Place the system architecture diagram here (5-layer polyglot microservices).

## Layers
1. Client — React SPA (port 3000)
2. API Gateway — Node.js (port 4000)
3. Auth Service — Node.js (port 3001)
4. Core Service — FastAPI (port 3002)
5. AI Service — Python/PyTorch (port 3003)
6. Data Layer — PostgreSQL (5432) + Redis (6379)
