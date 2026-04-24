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

```bash
cp .env.example .env
docker compose up
```

App runs at `http://localhost:3000`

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
