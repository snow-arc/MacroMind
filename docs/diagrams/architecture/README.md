# System Architecture Diagram

![Architecture Diagram](architecture-diagram.png)

## Overview

MacroMind is built on a **5-layer polyglot microservices architecture**. Each layer has a single responsibility and communicates with adjacent layers only through defined HTTP interfaces.

## Layers

| Layer | Service | Technology | Port |
|---|---|---|---|
| 1 | Client | React SPA | 3000 |
| 2 | API Gateway | Node.js + Express | 4000 |
| 3a | Auth Service | Node.js + Express | 3001 |
| 3b | Core Service | FastAPI (Python) | 3002 |
| 4 | AI Service | Python + PyTorch | 3003 |
| 5a | Database | PostgreSQL | 5432 |
| 5b | Cache | Redis | 6379 |

## Communication

```
Client → Gateway         HTTPS (public)
Gateway → Auth Service   HTTP /auth/verify (internal)
Gateway → Core Service   HTTP (internal, after auth passes)
Core → AI Service        HTTP POST /predict (internal)
Auth → PostgreSQL        Direct (users table only)
Core → PostgreSQL        Direct (all other tables)
Gateway → Redis          Rate limit counters
Auth → Redis             JWT blacklist + refresh tokens
AI → Redis               pHash result cache
```
