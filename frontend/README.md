<p align="center"><img src="public/macromind-logo.svg" alt="MacroMind" width="300"></p>

# MacroMind web

React frontend for MacroMind, an AI-powered nutrition and strength tracking system (JUST graduation project, 2025–2026).

**Stack:** React 18, Vite, TypeScript, Tailwind CSS, React Router, TanStack Query, Recharts, Axios.

## Run it

    npm install
    cp .env.example .env     # on Windows: copy .env.example .env
    npm run dev              # http://localhost:3000

`.env.example` turns on `VITE_MOCK=true`, which serves fake data so every screen works without the backend. Sign in with any valid email and any password. When the ASP.NET Core API is ready, set `VITE_MOCK=false` and point `VITE_API_URL` at it.

## Screens
Login · Dashboard (nutrition and strength) · Log meal · AI scanner (upload, confirm, log) · Workout logger · Strength (1RM, muscle balance, recommendations) · Analytics (weekly, monthly)

## Not built yet
Onboarding, history, settings, barcode scanning, custom foods and recipes, saved meals, quick entry, recipe library, meal planner, grocery lists, InBody entry.

## Structure
    public/          logo files and favicon
    src/components/  app shell (sidebar, top bar, mobile nav)
    src/pages/       one file per screen
    src/lib/         api client (token refresh), mock API

## API endpoints the client expects
- POST /auth/login {email,password} -> {accessToken, refreshToken}
- POST /auth/refresh {refreshToken} -> {accessToken, refreshToken}
- GET  /dashboard/today -> calories, targets, macros, meals[] (with type), strength{level,bwRatio,tonnage,lifts,note,prs[]}
- GET  /foods/search?q= -> Food[]
- POST /meals {foodId | scannedLabel, servings | grams, mealType, kcal, protein, carbs, fat}
- POST /scan (multipart "image") -> {top, alternatives[]} with per100 macros on each prediction
- POST /workouts {exercise, sets[{weight,reps}]}
- GET  /strength/progress?exercise= -> [{date, oneRepMax}]
- GET  /strength/overview and GET /analytics?range=weekly|monthly (shapes in src/lib/mockExtra.ts)
