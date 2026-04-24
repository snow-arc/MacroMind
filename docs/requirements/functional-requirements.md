# Functional Requirements

## FR-1: Authentication
- FR-1.1 Register with name, email, password
- FR-1.2 Passwords hashed with bcrypt (12 rounds)
- FR-1.3 JWT access token — 15 min expiry
- FR-1.4 Refresh token — 7 days, stored in Redis
- FR-1.5 Token refresh endpoint
- FR-1.6 Logout invalidates tokens in Redis
- FR-1.7 Gateway verifies JWT before every protected route

## FR-2: User Profile & Goals
- FR-2.1 User inputs age, weight, height, gender
- FR-2.2 User selects goal: lose / maintain / gain
- FR-2.3 System calculates daily calorie target (Mifflin-St Jeor + TDEE)
- FR-2.4 User can update profile at any time

## FR-3: Food Database
- FR-3.1 Database of foods with nutritional values per 100g
- FR-3.2 Full-text search by food name
- FR-3.3 Search results returned in < 300ms
- FR-3.4 Pre-seeded with 200+ common foods
- FR-3.5 Foods fetched from Nutritionix are cached in DB

## FR-4: Manual Meal Logging
- FR-4.1 Log a meal by selecting food + quantity in grams
- FR-4.2 Specify meal type: breakfast / lunch / dinner / snack
- FR-4.3 Calories and macros calculated server-side
- FR-4.4 Update a logged meal's quantity
- FR-4.5 Delete a meal log entry
- FR-4.6 Retrieve all meal logs for a specific date

## FR-5: Daily Dashboard
- FR-5.1 Show total calories consumed today
- FR-5.2 Show remaining calories (target − consumed)
- FR-5.3 Show macros breakdown (protein, carbs, fat)
- FR-5.4 List all meals logged today

## FR-6: AI Food Scanner
- FR-6.1 Accept food image upload
- FR-6.2 Classify food using EfficientNet-B3 (Food-101)
- FR-6.3 Return food name, confidence score, nutritional values
- FR-6.4 If confidence < 0.65 → return top-3 suggestions
- FR-6.5 User can confirm, edit, or reject the prediction
- FR-6.6 On confirm → auto-create a meal log entry
- FR-6.7 Cache results in Redis using pHash (TTL: 24h)
- FR-6.8 Store all predictions in DB

## FR-7: Meal History
- FR-7.1 View meal logs for any past date
- FR-7.2 Show daily nutritional summary per selected date

## FR-8: Analytics
- FR-8.1 Weekly chart: calories per day vs target (last 7 days)
- FR-8.2 Monthly view: average daily calorie intake

## FR-9: API Gateway
- FR-9.1 All client requests route through a single gateway
- FR-9.2 Rate limit: 60 requests/min per IP
- FR-9.3 Circuit breaker: opens after 5 consecutive failures, resets after 30s
- FR-9.4 Log every request and response with timestamp and IP
