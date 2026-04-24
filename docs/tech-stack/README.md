# Tech Stack — MacroMind

> **Project:** MacroMind | **Course:** AI491 — Application Track
> **Team:** Ahmad Alqahwaji · Qais Hatahet · Muhammad Alqasarwa
> **Supervisor:** Dr. Farah Alshunik | **Version:** 1.0 — April 2026

---

## Stack Overview

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite + Tailwind CSS + shadcn/ui |
| Charts | Recharts |
| HTTP Client | Axios |
| API Gateway | Node.js + Express |
| Auth Service | Node.js + Express + JWT + bcrypt + Prisma |
| Core Service | FastAPI (Python) + SQLAlchemy + Alembic |
| AI Service | Python + PyTorch + EfficientNet-B3 |
| AI Caching | pHash (imagehash) + Redis |
| Nutrition API | Nutritionix |
| Database | PostgreSQL |
| Cache & Sessions | Redis |
| Containers | Docker + Docker Compose |
| CI/CD | GitHub Actions |

---

## 1. Frontend — React 18 + Vite

**What it is:** React is a JavaScript library for building user interfaces using reusable components. Vite is the build tool that replaces Create React App with significantly faster startup and hot-reload.

**Why we chose it:**
- Component-based architecture allows each feature (Dashboard, Scanner, History) to be built and tested independently
- Vite starts the dev server in under 1 second, which speeds up daily development
- Largest ecosystem for UI libraries and charting tools
- All three team members have prior React experience

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Vue.js | Smaller ecosystem, fewer available UI component libraries |
| Angular | Too heavy and opinionated for a 14-week project |
| Plain HTML/CSS/JS | No component reuse, poor maintainability |

---

## 2. UI Styling — Tailwind CSS + shadcn/ui

**What it is:** Tailwind CSS is a utility-first CSS framework. shadcn/ui is a collection of pre-built accessible components built on top of Tailwind.

**Why we chose it:**
- Professional-looking UI with minimal custom CSS
- shadcn/ui components (cards, buttons, modals) are copy-paste ready — no npm package to maintain
- Tailwind classes make responsive design straightforward
- Consistent design system across all pages

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Bootstrap | Dated appearance, harder to customize |
| MUI (Material UI) | Heavy bundle size, opinionated design |
| Custom CSS | Time-consuming, inconsistent results across team members |

---

## 3. Charts — Recharts

**What it is:** A composable charting library built specifically for React.

**Why we chose it:**
- Native React components — works directly with JSX, no separate DOM manipulation
- Simple API for bar charts and line charts needed for analytics
- Responsive out of the box

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Chart.js | Requires a separate wrapper for React, less clean integration |
| D3.js | Too low-level, significant learning curve for a 14-week timeline |

---

## 4. HTTP Client — Axios

**What it is:** A promise-based HTTP client for JavaScript.

**Why we chose it:**
- Interceptors allow automatic JWT token injection on every request
- Automatic refresh token flow can be implemented in one interceptor
- Cleaner error handling than native fetch
- JSON serialization/deserialization is automatic

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Native Fetch API | No interceptors, manual JSON parsing, more boilerplate per request |

---

## 5. API Gateway — Node.js + Express

**What it is:** Node.js is a JavaScript runtime; Express is a minimal web framework for building HTTP servers.

**Why we chose it:**
- Best environment for I/O-heavy proxy work — non-blocking event loop handles concurrent forwarding efficiently
- Rate limiting libraries (`express-rate-limit`) and circuit breaker patterns are mature in the Node.js ecosystem
- Same language as Auth Service — reduces context switching for the developer (Ahmad)

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Nginx | Requires separate configuration language, harder to implement custom circuit breaker logic |
| Kong | Enterprise tool, complex setup for a student project |

---

## 6. Auth Service — Node.js + Express + JWT + bcrypt + Prisma

**What it is:** A dedicated microservice handling user registration, login, and token management.

**Why we chose it:**
- JWT ecosystem is most mature in Node.js/JavaScript (`jsonwebtoken` library)
- bcrypt is the industry standard for password hashing — adaptive cost factor prevents brute-force attacks
- Prisma provides type-safe database access with auto-generated client from schema
- Isolating auth into its own service means a bug in Core Service cannot affect authentication

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| PassportJS | Adds complexity without meaningful benefit at this scale |
| Raw pg (node-postgres) | No type safety, manual SQL injection prevention required |
| Sequelize | Verbose configuration compared to Prisma |

---

## 7. Core Business Service — FastAPI + Python

**What it is:** FastAPI is a modern Python web framework for building APIs with automatic OpenAPI documentation.

**Why we chose it:**
- Async-native: handles concurrent requests without blocking the event loop
- Auto-generates Swagger UI at `/docs` — the committee can view and test all endpoints live
- Pydantic models provide automatic input validation with clear error messages
- Same language as AI Service (Python) — easy internal HTTP calls between services
- Python is the team's strongest language for backend logic

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Django REST Framework | Too heavy, built for monoliths not microservices |
| Flask | No async support, no auto-validation, requires many additional libraries |

---

## 8. AI Service — Python + PyTorch + EfficientNet-B3

**What it is:** A dedicated microservice that receives food images, runs inference through a deep learning model, and returns food name with nutritional estimates.

### 8.1 EfficientNet-B3

**Why we chose it:**
- Achieves ~87% top-1 accuracy on Food-101 dataset (101 food categories, 101,000 images)
- Most efficient accuracy-to-parameter ratio among CNN architectures — faster inference on CPU than ResNet
- Pre-trained on ImageNet enables transfer learning: freeze base layers, fine-tune only classifier + last 2 blocks
- Input size 300×300 is a good balance between detail and processing speed

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| ResNet-50 | Larger model, similar accuracy, slower inference |
| MobileNetV3 | Faster but significantly lower accuracy (~78%) on food images |
| Vision Transformer (ViT) | High accuracy but requires GPU for practical inference speed |

### 8.2 PyTorch

**Why we chose it:**
- Industry standard for research and production ML in Python
- Dynamic computation graph enables easier debugging
- `torchvision` provides pre-trained EfficientNet-B3 weights directly

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| TensorFlow/Keras | Larger installation, less Pythonic API |
| ONNX-only inference | Good for production but not for training/fine-tuning |

---

## 9. pHash — Perceptual Hashing

**What it is:** An algorithm that generates a hash from the visual content of an image, not its raw bytes.

**Why we chose it:**
- MD5/SHA hashes only match byte-identical files — two photos of the same pizza from slightly different angles produce completely different MD5 hashes
- pHash detects visually similar images as the same → same cached result → no model inference needed
- Eliminates ~6 seconds of inference time per repeated scan
- Library: `imagehash` (Python) — 3 lines of code to implement

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| MD5/SHA | Misses all visually similar images, cache hit rate near 0% |
| No caching | Every request runs full model inference — unacceptable latency |

---

## 10. Nutrition API — Nutritionix

**What it is:** A third-party food and nutrition database API.

**Why we chose it:**
- Free tier: 500 API calls/day — sufficient for development and demo
- Large database: over 1 million food items with verified nutritional data
- Simple REST API with natural language queries (e.g., `"1 cup rice"`)

**Rate limit mitigation strategy:**
- `food_items` table in PostgreSQL caches every Nutritionix response permanently
- Database is checked first on every lookup — Nutritionix only called on cache miss
- 200+ common foods pre-seeded at startup to minimize API dependency

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Open Food Facts | Free but inconsistent data quality and coverage |
| USDA FoodData Central | Free but complex API, slow response times |

---

## 11. Database — PostgreSQL

**What it is:** An open-source relational database management system.

**Why we chose it:**
- Full-text search (GIN indexes) needed for food name search with < 300ms response requirement
- Complex aggregate queries for analytics (weekly/monthly summaries)
- ACID transactions guarantee meal log consistency
- UUID primary keys work natively

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| MySQL | Less powerful full-text search, fewer JSON features |
| MongoDB | No relational integrity, JOIN queries become application-level code |
| SQLite | Not suitable for concurrent multi-service access |

---

## 12. Cache & Session Store — Redis

**What it is:** An in-memory data structure store used as cache and session management.

**Why we chose it:**
- Sub-millisecond reads — token verification happens on every request, must be instant
- Native TTL per key — refresh tokens and pHash cache expire automatically without cron jobs
- JWT blacklist: when user logs out, invalidated token stored in Redis; Gateway checks on every request
- Three separate uses in one service: rate limit counters, JWT blacklist, AI result cache

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Memcached | No TTL per key, no persistence, no pub/sub for future use |
| Database-only session storage | Adds DB load on every request, too slow |

---

## 13. Containers — Docker + Docker Compose

**What it is:** Docker packages each service into an isolated container. Docker Compose orchestrates all containers together.

**Why we chose it:**
- One command to run all 7 services: `docker compose up`
- Eliminates "works on my machine" problem across 3 developers on different OS environments
- Committee demo requires zero setup — clone repo, run one command, app is live
- Each service runs in isolation — a crash in AI Service does not affect Auth Service

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Manual installation | 7 different tech stacks, incompatible versions across team members |
| Kubernetes | Production-grade orchestration, vastly overcomplicated for a 14-week project |
| Virtual machines | Too heavy, slow to start, not portable |

---

## 14. CI/CD — GitHub Actions

**What it is:** Automated workflows that run on every push to run tests and build Docker images.

**Why we chose it:**
- Native GitHub integration — no external service needed
- Free for public and student repositories
- YAML configuration is simple and readable
- Catches broken code before it reaches the `develop` branch

**Alternatives considered:**

| Alternative | Reason Rejected |
|---|---|
| Jenkins | Requires a separate server to host |
| CircleCI | Paid for private repos beyond free tier |
