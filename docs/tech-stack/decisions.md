# Tech Stack Decisions

## EfficientNet-B3
- Best accuracy/speed tradeoff for food recognition
- ~87% top-1 on Food-101 (101 food classes)
- Pretrained on ImageNet → transfer learning reduces training data needed
- Alternatives considered: ResNet-50 (heavier), MobileNet (less accurate)

## FastAPI (Core + AI Services)
- Async native → handles concurrent requests without blocking
- Auto-generates Swagger docs at /docs
- Same language (Python) as AI service → easier internal calls
- Alternatives considered: Django (too heavy), Flask (no async)

## Redis
- Microsecond reads for token verification on every request
- Native TTL → tokens expire automatically without a cron job
- pHash cache eliminates re-running AI inference on similar images
- Alternatives considered: Memcached (no TTL per key), DB only (too slow)

## pHash (Perceptual Hashing)
- MD5/SHA only matches byte-identical files
- pHash detects visually similar images → same pizza from different angle = cache hit
- Saves ~6 seconds per repeated scan
- Library: imagehash (Python)

## PostgreSQL
- Full-text search needed for food name queries
- Complex aggregate queries for analytics
- Reliable ACID transactions for meal logging
- Alternatives considered: MongoDB (no relational integrity)

## Docker + Docker Compose
- One command to run all 7 services: `docker compose up`
- Eliminates environment mismatch between team members
- Committee demo requires zero manual setup
- Alternatives considered: Manual install (7 different environments)

## Prisma (Auth Service)
- Type-safe DB access in Node.js
- Auto-generated client from schema
- Alternatives considered: Sequelize (verbose), raw pg (unsafe)

## SQLAlchemy + Alembic (Core Service)
- Pythonic ORM with clean migration support
- Alembic tracks schema changes with version files
- Alternatives considered: raw SQL (unsafe, unmaintainable)
