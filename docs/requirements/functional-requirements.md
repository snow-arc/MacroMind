# Functional Requirements — MacroMind

> **Project:** MacroMind | **Course:** AI491 — Application Track
> **Team:** Ahmad Alqahwaji · Qais Hatahet · Muhammad Alqasarwa
> **Supervisor:** Dr. Farah Alshunik | **Version:** 1.0 — April 2026

---

## 1. Introduction

MacroMind is a full-stack web application that enables users to track their daily nutrition and calorie intake. The system uses artificial intelligence to estimate nutritional values from food photographs, and allows manual food logging through a searchable food database. The application is built on a 5-layer polyglot microservices architecture.

**Intended Users:** Individuals who wish to monitor their daily nutrition, track progress toward weight goals, and make informed decisions about their food intake.

---

## 2. Scope

**In scope:**
- User registration, authentication, and session management
- Personal profile setup with automatic daily calorie target calculation
- Manual meal logging via food search
- AI-powered food recognition from uploaded photos
- Daily nutrition dashboard
- Meal history and weekly analytics
- REST API backend accessible via a single API Gateway

**Out of scope (Project 1):**
- Mobile application (web only)
- Barcode scanner integration
- Water intake tracker
- Social features or meal sharing
- Paid subscription tiers

---

## 3. Requirements

### Priority Legend

| Priority | Meaning |
|---|---|
| 🔴 High | Core functionality — must be delivered |
| 🟡 Medium | Important but not blocking |

---

### FR-1: User Authentication

| ID | Requirement | Priority |
|---|---|---|
| FR-1.1 | The system shall allow users to register using a name, email address, and password | 🔴 High |
| FR-1.2 | The system shall store passwords hashed using bcrypt with a minimum of 12 rounds | 🔴 High |
| FR-1.3 | The system shall reject registration if the email already exists in the database | 🔴 High |
| FR-1.4 | The system shall issue a JWT access token upon successful login with an expiry of 15 minutes | 🔴 High |
| FR-1.5 | The system shall issue a refresh token upon successful login with an expiry of 7 days, stored in Redis | 🔴 High |
| FR-1.6 | The system shall allow users to obtain a new access token using a valid refresh token | 🔴 High |
| FR-1.7 | The system shall invalidate both the access token and refresh token upon logout | 🔴 High |
| FR-1.8 | The API Gateway shall verify the JWT on every protected route before forwarding the request | 🔴 High |
| FR-1.9 | The system shall return HTTP 401 for any request with an invalid or expired token | 🔴 High |

---

### FR-2: User Profile & Goals

| ID | Requirement | Priority |
|---|---|---|
| FR-2.1 | The system shall allow users to enter age, weight (kg), height (cm), and gender | 🔴 High |
| FR-2.2 | The system shall allow users to select a goal: lose weight, maintain weight, or gain weight | 🔴 High |
| FR-2.3 | The system shall calculate the daily calorie target using the Mifflin-St Jeor formula and TDEE | 🔴 High |
| FR-2.4 | The system shall apply a goal adjustment: −500 kcal for lose, 0 for maintain, +300 kcal for gain | 🔴 High |
| FR-2.5 | The system shall allow users to update their profile information at any time | 🟡 Medium |
| FR-2.6 | The system shall recalculate the daily calorie target automatically whenever the profile is updated | 🔴 High |

---

### FR-3: Food Database

| ID | Requirement | Priority |
|---|---|---|
| FR-3.1 | The system shall maintain a database of food items with nutritional values per 100 grams | 🔴 High |
| FR-3.2 | The system shall support full-text search of food items by name | 🔴 High |
| FR-3.3 | The system shall return food search results in under 300 milliseconds | 🔴 High |
| FR-3.4 | The system shall be pre-seeded with a minimum of 200 common foods at first launch | 🟡 Medium |
| FR-3.5 | The system shall retrieve nutritional data from the Nutritionix API when a food item is not found locally | 🔴 High |
| FR-3.6 | The system shall store any food item retrieved from Nutritionix in the local database to avoid repeated API calls | 🟡 Medium |

---

### FR-4: Manual Meal Logging

| ID | Requirement | Priority |
|---|---|---|
| FR-4.1 | The system shall allow users to log a meal by selecting a food item and specifying a quantity in grams | 🔴 High |
| FR-4.2 | The system shall allow users to specify the meal type: breakfast, lunch, dinner, or snack | 🔴 High |
| FR-4.3 | The system shall calculate calories, protein, carbohydrates, and fat server-side based on quantity | 🔴 High |
| FR-4.4 | The system shall never allow calorie calculation to occur on the client side | 🔴 High |
| FR-4.5 | The system shall allow users to update the quantity of a previously logged meal | 🟡 Medium |
| FR-4.6 | The system shall allow users to delete a logged meal entry | 🟡 Medium |
| FR-4.7 | The system shall retrieve all meal logs for a specific date on request | 🔴 High |

---

### FR-5: Daily Dashboard

| ID | Requirement | Priority |
|---|---|---|
| FR-5.1 | The system shall display the total calories consumed for the current day | 🔴 High |
| FR-5.2 | The system shall display remaining calories (daily target minus consumed) | 🔴 High |
| FR-5.3 | The system shall display a macronutrient breakdown showing total protein, carbohydrates, and fat for the day | 🔴 High |
| FR-5.4 | The system shall display a list of all meals logged for the current day grouped by meal type | 🔴 High |

---

### FR-6: AI Food Scanner

| ID | Requirement | Priority |
|---|---|---|
| FR-6.1 | The system shall accept a food image upload from the user | 🔴 High |
| FR-6.2 | The system shall classify the food in the image using EfficientNet-B3 trained on the Food-101 dataset | 🔴 High |
| FR-6.3 | The system shall return the predicted food name, confidence score, and nutritional values per serving | 🔴 High |
| FR-6.4 | The system shall display the top 3 predictions when the confidence score is below 0.65 | 🔴 High |
| FR-6.5 | The system shall always allow the user to manually override or edit the AI prediction | 🔴 High |
| FR-6.6 | The system shall allow the user to confirm the AI prediction, which automatically creates a meal log entry | 🔴 High |
| FR-6.7 | The system shall cache AI results in Redis using perceptual hashing (pHash) with a TTL of 24 hours | 🟡 Medium |
| FR-6.8 | The system shall return a cached result without running model inference when a visually similar image has been processed within the TTL window | 🟡 Medium |
| FR-6.9 | The system shall store all AI predictions in the database regardless of whether the user confirms them | 🟡 Medium |
| FR-6.10 | The AI scan endpoint shall return a result in under 6 seconds | 🔴 High |

---

### FR-7: Meal History

| ID | Requirement | Priority |
|---|---|---|
| FR-7.1 | The system shall allow users to view meal logs for any past date | 🔴 High |
| FR-7.2 | The system shall display a daily nutritional summary (total calories and macros) for any selected date | 🔴 High |

---

### FR-8: Analytics

| ID | Requirement | Priority |
|---|---|---|
| FR-8.1 | The system shall provide a weekly analytics view showing calories consumed per day versus the daily target for the last 7 days | 🔴 High |
| FR-8.2 | The system shall display weekly analytics as a bar chart | 🟡 Medium |
| FR-8.3 | The system shall provide a monthly view showing average daily calorie intake | 🟡 Medium |

---

### FR-9: API Gateway

| ID | Requirement | Priority |
|---|---|---|
| FR-9.1 | The system shall route all client requests through a single API Gateway | 🔴 High |
| FR-9.2 | The Gateway shall enforce a rate limit of 60 requests per minute per IP address | 🔴 High |
| FR-9.3 | The Gateway shall implement a circuit breaker that opens after 5 consecutive failures to a downstream service | 🔴 High |
| FR-9.4 | The circuit breaker shall enter half-open state after 30 seconds and close on a successful test request | 🔴 High |
| FR-9.5 | The Gateway shall log every incoming request and outgoing response with method, path, status code, IP, and timestamp | 🟡 Medium |
| FR-9.6 | The routes `/auth/register` and `/auth/login` shall be accessible without a valid JWT | 🔴 High |
| FR-9.7 | All other routes shall require a valid JWT | 🔴 High |

---

## 4. Non-Functional Requirements

| Category | Requirement | Target |
|---|---|---|
| Performance | API response time | < 400ms |
| Performance | AI scan response time | < 6 seconds |
| Performance | Food search response time | < 300ms |
| Security | Password storage | bcrypt, 12 rounds minimum |
| Security | SQL injection prevention | ORM only (SQLAlchemy / Prisma) — no raw SQL |
| Security | Input validation | Pydantic (FastAPI) + Joi (Node.js) on all endpoints |
| Scalability | Service independence | Any single service can be scaled via Docker replicas |
| Reliability | Fault isolation | Circuit Breaker prevents cascading failures |
| Observability | Structured logging | Winston (Node.js) + Python logging across all services |
| Environments | Configuration separation | `.env.development` + `.env.production` — never shared |

---

## 5. Calorie Target Formula

```
BMR (male)   = (10 × weight_kg) + (6.25 × height_cm) − (5 × age) + 5
BMR (female) = (10 × weight_kg) + (6.25 × height_cm) − (5 × age) − 161

TDEE = BMR × 1.375   (sedentary / student activity level)

Goal adjustment:
  Lose weight   → TDEE − 500 kcal
  Maintain      → TDEE
  Gain weight   → TDEE + 300 kcal
```
