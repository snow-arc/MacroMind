# Integration contract map

> MM-001 F05 handoff. This is an evidence map, not an agreement to change any
> client or server contract. Unavailable refs and unverified behavior are called
> out explicitly.

## Evidence scope

The backend foundation review records
`feature/backend-foundation` at
`3c32d25234d35159ba9359d920cbf0a6fb450a67`. Local `.git/packed-refs` records
the remote-tracking refs below. Local git object access was denied; the frontend
and AI source paths cited here were cross-checked through public, immutable
GitHub raw/tree endpoints at the exact pinned SHAs. This documents source, not
runtime behavior.

| Ref | SHA | Evidence status |
|---|---|---|
| `refs/remotes/origin/feature/frontend-redesign` | `32e7db33281f87ee3c04c8dd85dfedad9663a747` | Pinned locally; relevant source cross-checked publicly |
| `refs/remotes/origin/feature/ai-service` | `48c2498be1d7be017eea6e82b6535140c576355c` | Pinned locally; relevant source cross-checked publicly |
| `refs/remotes/origin/develop` | `363184eca2572681a134149c95e91d03629765e5` | Pinned locally; relevant tree cross-checked publicly |

Normal read-only `git show <SHA>:<path>` access was attempted but shell
permission was denied. No fetch or local permission workaround was used.
Public source links are used below instead.

## Backend endpoints present in this working tree

Source: [`backend/src/MacroMind.Api/Program.cs`](../../backend/src/MacroMind.Api/Program.cs).

| Method | Path | Observed behavior | Status |
|---|---|---|---|
| GET | `/api/health` | Returns JSON `{ "status": "Healthy" }`; liveness only. | 200 |
| GET | `/api/health/ready` | Calls `DependencyReadiness.IsReadyAsync`; returns `{ "status": "Healthy" }` or `{ "status": "Unhealthy" }`. | 200 or 503 |
| GET | `/openapi/v1.json` | OpenAPI document mapped only in Development. | 200 Development; 404 Production |

The readiness implementation is
[`backend/src/MacroMind.Infrastructure/Health/DependencyReadiness.cs`](../../backend/src/MacroMind.Infrastructure/Health/DependencyReadiness.cs):
it probes PostgreSQL and Redis and reports ready only when both probes succeed.
The readiness 200/503 behavior is in endpoint source; OpenAPI 200 in Development
and 404 in Production are specified by the current README and conditional route
mapping. These are source-documented behaviors, not runtime test results. The
README documents host port 5080; a running host was not verified. No .NET auth,
nutrition/feature, or AI-proxy endpoints are established by these files.

## Frontend source contract (not a .NET contract)

Frontend snapshot:
[`frontend/src/lib/api.ts`](https://github.com/snow-arc/MacroMind/blob/32e7db33281f87ee3c04c8dd85dfedad9663a747/frontend/src/lib/api.ts),
[`pages/Login.tsx`](https://github.com/snow-arc/MacroMind/blob/32e7db33281f87ee3c04c8dd85dfedad9663a747/frontend/src/pages/Login.tsx),
[`components/Layout.tsx`](https://github.com/snow-arc/MacroMind/blob/32e7db33281f87ee3c04c8dd85dfedad9663a747/frontend/src/components/Layout.tsx),
and [`App.tsx`](https://github.com/snow-arc/MacroMind/blob/32e7db33281f87ee3c04c8dd85dfedad9663a747/frontend/src/App.tsx).

Default Axios base URL is `http://localhost:4000/api` (overridden by
`VITE_API_URL`); `VITE_MOCK=true` installs the demo adapter. Relative endpoints:

| Client action | Method/path | Request/response observed in source | Client handling |
|---|---|---|---|
| Login | POST `/auth/login` | `{email,password}`; expects `{accessToken,refreshToken}` | Saves both in localStorage keys `mm_access`, `mm_refresh`; navigates `/`; all failures show generic incorrect credentials message. |
| Register | — | No registration page/call in observed App routes/pages. | Not implemented in this frontend snapshot. |
| Refresh | POST `${baseURL}/auth/refresh` using plain Axios | `{refreshToken}`; expects `{accessToken,refreshToken}` | On any API 401 with refresh token, retries original request once; failed refresh clears stored tokens and redirects `/login`. |
| Logout | No HTTP call | Layout clears both local tokens and navigates `/login`. | Client-only logout; server revocation semantics absent. |

The request interceptor adds `Authorization: Bearer <mm_access>` when present.
The app’s route guard only tests presence of `mm_refresh`. The mock returns
HTTP 200 token-shaped objects for login/refresh; this is a placeholder, not a
server response or validation. No matching .NET auth routes exist in the
inspected backend source.

## Frontend feature calls and mocks

All paths below use the same base URL and are client-source observations:

| Page/call | Method/path | Payload/query and expected shape | Demo mock |
|---|---|---|---|
| Dashboard | GET `/dashboard/today` | Expects calories/targets, macro totals, meals, strength summary; `mockExtra.ts` supplies synthetic shape. | Yes |
| Foods | GET `/foods/search?q=...`; POST `/meals` | Search expects food rows; log sends `{foodId,servings:1}`. | Yes |
| Scanner | POST `/scan` | `FormData` field `image`, 15,000 ms Axios timeout; expects `{top:{label,confidence,per100:{kcal,protein,carbs,fat}},alternatives:[...]}`. On confirm POST `/meals` with `scannedLabel,grams,mealType,kcal,protein,carbs,fat`. | Yes, synthetic scanner result and alternating confidence |
| Workouts | GET `/strength/progress?exercise=...`; POST `/workouts` | Expects date/oneRepMax rows; posts `{exercise,sets:[{weight,reps}]}`. | Yes |
| Strength | GET `/strength/overview` | Expects strength level/lifts/series/balance/recommendations shape. | Yes |
| Analytics | GET `/analytics?range=weekly|monthly` | Expects target, summary metrics, and day rows. | Yes |

Evidence paths: frontend `src/pages/{Dashboard,Foods,Scanner,Workouts,Strength,Analytics}.tsx`,
`src/lib/mock.ts`, and `src/lib/mockExtra.ts`, all at
[frontend SHA `32e7db33281f87ee3c04c8dd85dfedad9663a747`](https://github.com/snow-arc/MacroMind/tree/32e7db33281f87ee3c04c8dd85dfedad9663a747/frontend).
Mock adapter resolves configured demo calls with status 200; unknown mock URLs
reject with 404. These mock behaviors do not prove corresponding server routes.
No matching feature routes were found in inspected .NET endpoint source.

## AI service source versus frontend scanner

AI source snapshot: [`ai-service/app/main.py`](https://github.com/snow-arc/MacroMind/blob/48c2498be1d7be017eea6e82b6535140c576355c/ai-service/app/main.py),
[`app/service.py`](https://github.com/snow-arc/MacroMind/blob/48c2498be1d7be017eea6e82b6535140c576355c/ai-service/app/service.py),
[`training/macromind_ai/infer/predictor.py`](https://github.com/snow-arc/MacroMind/blob/48c2498be1d7be017eea6e82b6535140c576355c/ai-service/training/macromind_ai/infer/predictor.py),
and [`training/configs/default.toml`](https://github.com/snow-arc/MacroMind/blob/48c2498be1d7be017eea6e82b6535140c576355c/ai-service/training/configs/default.toml).

FastAPI declares `POST /predict` with optional multipart `file` and optional
form `url`; if neither is supplied it returns 400. The response comes from
`Service.predict`: `{token,predictions,portion,box,confident}`. Each prediction
has `{label,confidence,name,nutrition}`; top-k defaults to 3 (configurable),
confidence is a numeric probability, and `confident` compares the top result to
configured threshold (0.5 in this snapshot). `box` is nullable. `portion` is
service-estimated. No model-version field is returned in this response.
`download_timeout=15` is config for URL image download, not a declared global
HTTP request timeout. Invalid image/value errors map to 400. Additional routes:
`POST /feedback` with `{token,label}` (400 blank label, 404 expired token);
`POST /weight` with `{token,grams}` (positive, max-configured grams; 404 unknown
token); plus owner/review routes. `POST /retrain`, `GET /stats`,
`/review/*`, and `/weight` are AI service routes, not frontend integration.

The redesigned frontend scanner calls its configured API base `/scan`, not the
AI service’s `/predict`, and expects a different `{top,alternatives}` schema
with `per100` nutrition. Its mock demonstrates the UI only. Source evidence
does not establish a gateway/proxy translating `/scan` to `/predict`; no direct
AI host URL is present in the scanner call. Therefore route ownership and
translation are **unagreed/unknown**, and this integration is not established.
README assignments list Ahmad for AI Service + Gateway + Infrastructure and
Muhammad for Frontend as coordination contacts only, not approval or contract
ownership.

## Handoff gaps / evidence needed

1. Registration and backend auth behavior remain absent in the observed
   frontend/.NET sources; confirm desired contract and auth decision owner.
2. At develop SHA `363184eca2572681a134149c95e91d03629765e5`, the recursive tree
   shows `auth-service/src/routes/.gitkeep` only (no route implementation).
   Legacy auth method/path/DTO behavior is therefore a placeholder/absent, not
   an alternative contract. Frontend SHA also contains no auth route server.
3. Agree who owns `/scan` and whether/how it maps to AI `/predict`, including
   image field conversion, response adaptation, failures, and timeout policy.
4. Team assignments from root README are coordination contacts only: Qais
   (Auth/Core/Database), Ahmad (AI/Gateway/Infrastructure), Muhammad (Frontend).
   No approval is evidenced.
5. Recheck backend source at the intended review ref. All entries are source
   observations, not runtime or acceptance results.
