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
it concurrently probes PostgreSQL, general Redis and dedicated volatile auth
Redis, and reports ready only when all three probes succeed.
The readiness 200/503 behavior is in endpoint source; OpenAPI 200 in Development
and 404 in Production are specified by the current README and conditional route
mapping. These are source-documented behaviors, not runtime test results. The
README documents host port 5080. See the MM-002 auth and MM-003 profile routes
below; no .NET nutrition logging or AI-proxy endpoints are established here.

## MM-002 authentication contract

This is the backend implementation contract, not a claim of end-to-end
frontend integration. Requests and responses use UTF-8 JSON where indicated;
auth never issues or reads cookies. All responses under `/api/auth` send
`Cache-Control: no-store`.

| Method and path | Request | Success | Other endpoint statuses |
|---|---|---|---|
| POST `/api/auth/register` | JSON `{name,email,password}`; anonymous | `201 {id,name,email}` | `400` invalid JSON/fields, `409` duplicate normalized email, `415` non-JSON, `429` throttled, `503` database unavailable |
| POST `/api/auth/login` | JSON `{email,password}`; anonymous | `200 {accessToken,refreshToken}` | `400` malformed JSON, `401` generic invalid credentials (same response for unknown email and wrong password), `415` non-JSON, `429` throttled, `503` dependency unavailable |
| POST `/api/auth/refresh` | JSON `{refreshToken}`; anonymous | `200 {accessToken,refreshToken}` | `401` missing, malformed, expired, revoked or already-used credential, `429` throttled, `503` store unavailable |
| POST `/api/auth/logout` | `Authorization: Bearer <accessToken>`; no body required | `204` known session deleted | `401` not authenticated or session not active (including failed live check), `503` if deletion status is indeterminate |
| GET `/api/auth/me` | `Authorization: Bearer <accessToken>` | `200 {id,name,email}` | `401` missing/invalid bearer, user or live session (including failed live check), `503` database unavailable |

Anonymous routes ignore bearer headers. An explicit unlisted `Origin` is
rejected with `403` before auth side effects, including on otherwise valid
requests. Exact configured origins are allowed by CORS without credentials;
calls without `Origin` (e.g. non-browser clients) are allowed and still require
the appropriate explicit credential. Cookies, HTML form submissions and ambient
browser credentials do not authenticate any route.

Registration trims names and email, uses invariant case normalization for the
database uniqueness check, and stores bcrypt cost-12 hashes only. Names are
bounded to 100 characters and trimmed email to 254 characters. Registration
passwords require at least 8 characters and at most 72 UTF-8 bytes; login also
enforces the 72-byte limit. JSON auth bodies are bounded to 4 KiB.

Access tokens use HS256 with exact configured issuer/audience, 900 seconds
from issue to expiry, and zero clock skew. Protected calls also require a live
same-user session via Redis primary; JWT expiry alone does not confer access.
The refresh token is opaque to clients. Redis stores only its hash, bound to
the user and session, with a fixed seven-day TTL from login. A refresh atomically
replaces the hash without extending that TTL. Two uses of one token cannot
both succeed; clients must replace their token pair on success. Logout deletes
the session without a blacklist and renders its access and refresh tokens
unusable. After a lost response or timeout a write may already have reached
Redis; an indeterminate result never counts as a successful refresh or logout.
Auth sessions use only `AuthRedis:ConnectionString`, never general Redis.
The supported store is a dedicated standalone Redis 7+ primary that starts
empty on every process restart; persistent recovery, snapshots, proxies and
replica failover are excluded. A restart intentionally requires new logins:
it cannot be used as a way to restore sessions. See the
[deployment requirements](../../README.md#optional-local-postgresql-and-redis-instances)
for the external-store constraints and fixture procedure.

Register, login and refresh are limited independently to 3, 5 and 12 requests
per minute respectively per immediate client IP, without a waiting queue.
These fixed-window limits are in-memory and **per API instance**. Forwarded
IP headers are not trusted; a proxy/NAT can cause clients to share a limit,
and the limits are not a distributed abuse control.

## MM-003 profile contract

The pinned frontend has no profile API call; this is a backend contract, not
an integration claim. Both operations require an active bearer `AuthSubject`
and operate only on that subject's profile. Responses, including errors, are
`Cache-Control: no-store`. The exact configured `Auth:AllowedOrigins` may use
GET and PUT with `Authorization` and `Content-Type`, without credentials.
An explicit hostile `Origin` receives `403` before authentication or
persistence; calls without `Origin` still require a bearer. Auth route CORS
does not gain PUT.

| Method and path | Request | Success | Other statuses |
|---|---|---|---|
| GET `/api/profile` | No query, or one `asOf=YYYY-MM-DD` | `200` current or latest qualifying revision | `400` invalid, duplicate or unknown query; `401` unauthenticated; `403` forbidden origin; `404` no qualifying revision; `503` storage unavailable |
| PUT `/api/profile` | No query; full UTF-8 JSON object, at most 4 KiB | `200` resulting revision | `400` invalid or oversized payload; `401` unauthenticated; `403` forbidden origin; `404` owner account absent; `415` non-JSON; `503` storage unavailable |

Each of these keys is required exactly once and is case-sensitive:

| Key | Value |
|---|---|
| `timeZone` | IANA time-zone ID supported by the host, including `UTC` |
| `ageYears` | JSON integer, 1–130 inclusive |
| `heightCm` | JSON fixed-point number, greater than 0 and at most 300 |
| `weightKg` | JSON fixed-point number, greater than 0 and at most 1000 |
| `biologicalSex` | `female`, `male` or JSON `null` |
| `goalPreference` | `lose`, `maintain` or `gain` |
| `leanMassKg` | JSON `null`, or a fixed-point number greater than 0 and at most `weightKg` |

Fixed-point values have at most two fractional digits; quoted numbers and
exponents are not accepted. Unknown or duplicate fields, including ownership,
dates or targets, are rejected. The response includes those seven fields,
`recordedAtUtc` (ISO UTC), `localDate`, `effectiveDate` (both `YYYY-MM-DD`), and
`target: {"status":"unavailable","reason":"policyNotApproved","kcal":null}`.
No identity is returned. No user data is evaluated by the synthetic formula,
and neither current nor historical responses provide a numerical target.

Changed writes append immutable revisions and serialize per owner. For each
new revision the server derives `localDate` from its UTC instant and the
submitted zone; `effectiveDate` is the later of that local date and the previous
effective date. A zone change cannot backdate history. GET `asOf` chooses the
latest effective date at or before the requested date, breaking same-day ties
by newest revision. Identical PUTs return the existing revision without date
changes. Null lean mass means unknown, not zero or the previous measurement.

## MM-004 food catalog contract

This approved backend contract supersedes the pinned frontend Foods call.
Replace legacy `GET /api/foods/search` with `GET /api/foods`, read the
paginated `items`, and use nested `per100g` instead of flat nutrients. There is
no legacy alias, and `/api/meals` is out of scope.

Every food operation requires an active bearer, except browser CORS preflight.
The food CORS policy allows exact `Auth:AllowedOrigins` with `Authorization`
and `Content-Type`, without credentials; an explicit unlisted origin gets
`403`. Food responses, including errors and preflight, use `Cache-Control:
no-store`.

| Method and path | Request | Success |
|---|---|---|
| GET `/api/foods` | Optional `q`, `page`, `pageSize`; no duplicates or unknown keys | `200 {items,page,pageSize,hasNext}` |
| GET `/api/foods/{id}` | Food UUID | `200 Food` |
| GET `/api/foods/barcode/{gtin}` | ASCII GTIN-8, UPC-A, GTIN-13 or GTIN-14 with valid check digit | `200 Food` |
| POST `/api/foods/custom` | Food write JSON | `201 Food` and detail `Location` |
| PUT `/api/foods/custom/{id}` | Food UUID and full replacement JSON | `200 Food` |
| DELETE `/api/foods/custom/{id}` | Food UUID | `204` |

Page numbers are 1-based (default 1, max 1000), with size default 20 and max
50. An explicit `q` must contain searchable text and be at most 120 characters.
Search matches all PostgreSQL `simple` full-text terms over name plus brand,
filters to shared and caller-owned rows before paging, and orders by name then
UUID. For barcode lookup, equivalent codes normalize to 14 characters with
leading zeros; a caller-owned match takes precedence over a shared match.

`Food` contains `{id,name,brand,gtin,isCustom,source,sourceId,per100g}`. A write
accepts only `{name,brand?,gtin?,per100g}` (UTF-8 JSON, at most 4 KiB). Name
is trimmed to 1–160 characters; a non-null brand is trimmed to 1–120.
Ownership and provenance are server controlled: custom rows have source
`manual` and null `sourceId`. A shared food is read-only through this API.

`per100g` requires `energyKcal` (0–1000); `proteinG`, `carbohydrateG`, and
`fatG` (0–100); and `carbohydrateBasis` (`total` or `available`). Optional
`fiberG` and `sugarsG` range from 0–100; `sodiumMg` from 0–100000. Numeric
fields are JSON fixed-point numbers with at most three fractional digits.
Omitted or null optional nutrients mean unknown; explicit zero stays zero.

Invalid input yields `400`, non-JSON writes `415`, and missing or inactive
authentication `401`. Missing and inaccessible foods yield the same `404`;
a valid unmatched barcode also yields `404` (offer custom creation rather than
inventing data). An own-GTIN uniqueness conflict is `409`; food storage
unavailability is `503`. Other users' GTINs cannot cause that conflict.

### Isolated fixture handoff

After applying `20270101000000_AddFoodCatalog` to the dedicated disposable
test database, seed synthetic shared rows using a parameterized insert into
`"Foods"` with `"OwnerId"` null. Supply fixed test UUIDs, a synthetic `"Source"`
and distinct `"SourceId"` values, `"Name"`, `"EnergyKcal"`, `"ProteinG"`,
`"CarbohydrateG"`, `"FatG"` and `"CarbohydrateBasis"`; optionally supply
`"Brand"`, canonical `"Gtin"`, `"FiberG"`, `"SugarsG"` and `"SodiumMg"`. Omit
`"SearchVector"`: PostgreSQL generates it. Commit before HTTP requests and
clean up by the fixture's IDs or dispose the fixture database; do not seed a
shared or production environment. There is no API for shared inserts.

The GIN index is `"IX_Foods_SearchVector"`, the owner index is
`"IX_Foods_OwnerId"`, and the partial unique indexes are `"UX_Foods_SharedGtin"`,
`"UX_Foods_CustomGtin"` and `"UX_Foods_SharedSource"`. Search plan/timing needs a
live synthetic dataset and an unforced `EXPLAIN (ANALYZE, BUFFERS)`; the
migration and index definitions alone are not evidence of index use.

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
server response or validation. MM-002 implements the JSON transport above
without changing the client. Refresh is shared within one page, not across tabs;
tabs can race on the same refresh token, and the failed refresh clears local
tokens and redirects to login. The UI logout still only clears local state and
does not revoke the server session. Both tokens are readable by JavaScript in
`localStorage`, so an XSS compromise can steal them; the lack of cookie
authentication mitigates ambient-credential CSRF, not XSS.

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
No matching feature routes were found at the original review baseline.
See MM-004 above for the new .NET food catalog contract.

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

1. The observed frontend has no registration or server logout call; neither
   action is integrated with that client.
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
