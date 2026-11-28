# Shio — Design Doc

> **Shio** (塩, salt) — a weekly meal planner and shared shopping list for our household.
> Sibling app to **Suna** (砂, sand), our personal finance tracker. Same stack, same conventions.

Status: Draft v0.1 · 2026-11-17 · Owner: Rafael

---

## 1. Why we're building this

An analysis of our household finances in Suna (Nov 2025 – Oct 2026) showed:

- **We're running a deficit** of roughly **¥77K/month** on recurring income vs. spending (income ≈ ¥9.07M/yr take-home incl. bonuses, spending ≈ ¥10.0M/yr). Last year looked break-even only because of ~¥2.1M in one-off money.
- **Groceries are the largest flexible cost: ~¥117K/month (~¥1.41M/yr).** Much of it was hidden under "daily goods" (AEON ≈ ¥560K/yr, Costco ≈ ¥138K/yr).
- **We shop almost every day:** 783 grocery purchases on 270 different days in 12 months (~13–15 purchases/week), average basket **¥1,750**.
  - 371 purchases under ¥1,000 (¥160K/yr) and 272 between ¥1,000–3,000 (¥505K/yr) → **¥665K/yr in small top-up baskets**, which is where unplanned buying happens.
- Last-minute takeout (Hotto Motto, McDonald's, Karayama, Ruka Deli, etc.) adds ~¥15K/month.

**Goal:** plan the week's meals together on the weekend, shop once on Monday (plus an optional mid-week top-up), and stop the daily store runs.

**Target savings:** ~¥20–25K/month (~¥250–300K/yr) on groceries + ~¥3–5K/month on takeout. That cuts the monthly deficit by about a third.

## 2. Success metrics

| Metric | Today | Target |
|---|---|---|
| Grocery spend / month | ~¥117K | ≤ ¥95K |
| Grocery shopping days / week | ~5 | ≤ 2–3 |
| Purchases under ¥1,000 / month | ~31 | ≤ 8 |
| Takeout / eating out / month | ~¥15K | ≤ ¥10K |

Measured from Suna's transaction data (see Phase 2).

## 3. Users

Two users, one household: Rafael and his wife. Both are equal editors. Both use phones primarily (planning on the couch, checking off items in the store), desktop occasionally. UI language: English first, Japanese labels for ingredients are fine (store products are in Japanese). Time zone: **Asia/Tokyo**.

## 4. The weekly workflow (the core loop)

```
Sat/Sun  ── Plan next week together: pick a dinner for each day (Mon–Sun)
   │         reuse saved recipes, mark leftover nights, eating-out nights
   ▼
Sun      ── "Finalize week" → shopping list generated
   │         (ingredients aggregated, pantry staples subtracted, grouped by store)
   │         → Google Calendar updated: dinners + Monday shopping event
   ▼
Mon      ── Shop: both can open the list, check items off live, split the list
   │         across stores (e.g. staples at Gyomu Super/OK, rest at AEON)
   ▼
Wed      ── Optional top-up: items flagged "fresh, buy mid-week" (fish, bread, etc.)
   ▼
Mon–Sun  ── Cook from the plan; swap days if needed (calendar follows)
```

## 5. Scope

### MVP (v1)

1. **Household & sign-in**
   - Google Sign-In (OAuth 2.0) for both users; same Google consent also grants Calendar access.
   - One household; the first user creates it and invites the partner by email (invite link).

2. **Recipe library**
   - Fields: name, notes/steps (free text or URL), servings, prep time, tags (e.g. `quick`, `kids-like`, `batch`, `fish`), ingredients.
   - Ingredient line: name, quantity, unit (g, ml, 個, 本, パック, tbsp…), optional store preference, optional "fresh → buy mid-week" flag.
   - Quick-add a meal without a full recipe (e.g. "Curry", no ingredient list yet).

3. **Week planner**
   - Week view Mon–Sun; default slot is **dinner**; breakfast/lunch slots can be enabled in settings.
   - Each slot: a recipe, a quick meal, **Leftovers** (links to the source day, adds no ingredients), or **Eating out** (adds nothing; tracked for metrics).
   - Servings per meal (default household size: 4).
   - "Copy last week" and "Repeat a past week" to make planning fast.
   - Week states: `draft` → `finalized`. Edits after finalizing are allowed and re-sync the list and calendar.

4. **Shopping list**
   - Generated from the finalized week: aggregate same ingredient + unit across meals; scale by servings.
   - Subtract **pantry staples** (things we always have: rice, soy sauce, salt, oil…) — user-maintained list, can be toggled "running low" to add to the list.
   - Manual extra items (toilet paper, etc.).
   - Group by **store** (AEON, Gyomu Super, OK, Costco, Ito-Yokado, Other — editable list) and then by section (produce, meat/fish, dairy, frozen, dry goods, household).
   - Two trips: **Monday** (default) and **Mid-week top-up** (items flagged fresh).
   - Check-off shared between both phones in near-real time (polling every ~5 s while the list is open is fine for MVP).
   - Optional: record the receipt total per trip (feeds the metrics until the Suna link exists).

5. **Google Calendar sync** (see §6)

6. **Installable on phones** — PWA (add to home screen), mobile-first layout.

### Later

- **Phase 2 — Suna integration:** weekly grocery budget (e.g. ¥22K/week) vs. actual spend pulled from Suna (AEON/OK/Gyomu/Costco/Ito-Yokado transactions), trips-per-week metric, takeout tracking. Shown on a small Shio dashboard.
- **Phase 3 — AI help (Anthropic API, same as Suna):** suggest a week plan from our recipe history and tags, "use up leftovers" suggestions, import a recipe from a URL (Kurashiru, Cookpad, etc.) and parse ingredients, translate ingredient names JP↔EN.
- Two-way calendar sync (moving a dinner event in Google Calendar moves it in Shio).
- Price memory per item/store to estimate the list total before shopping.

### Non-goals (for now)

- Nutrition/calorie tracking.
- Online grocery ordering integrations.
- More than one household / multi-tenant SaaS.

## 6. Google Calendar integration

**Approach (MVP): one-way sync Shio → Google Calendar, into a dedicated calendar in each partner's account.**

- On first connect, Shio creates a secondary calendar named **"Shio · Meals"** in that user's Google account and stores its `calendarId`.
- Scope: `https://www.googleapis.com/auth/calendar.app.created` (lets the app create its own calendars and manage events on them only, without reading our personal calendars). Plus `openid email profile` for sign-in.
- Each partner connects their own Google account → both calendars get the same events. This avoids needing calendar-sharing (ACL) permissions.
  - *Alternative considered:* one shared calendar owned by one account and shared via ACL. Needs the broader `calendar` scope. Rejected for MVP.

**Events written**

| Event | When | Title | Description |
|---|---|---|---|
| Dinner | Each planned day, default 18:30–19:30 (configurable) | `Dinner · Chicken curry` | Servings, link back to the recipe in Shio, "Leftovers from Tue" when relevant |
| Shopping | Monday, default 10:00–11:00 (configurable) | `Shio · Shopping (AEON, Gyomu)` | Plain-text checklist grouped by store + link to the live list |
| Top-up | Mid-week day if there are fresh items, default Wed | `Shio · Top-up` | Fresh items only |
| Prep reminder (optional) | Evening before a meal that needs thawing/marinating | `Prep · Take out fish` | — |

Eating-out nights create no event (or an optional `Eating out` event — setting).

**Sync mechanics**

- Store a mapping row per (user, entity) → `google_event_id` (see `calendar_events` table). Sync is an **idempotent upsert**: create if missing, patch if changed, delete if the meal/trip was removed.
- Trigger: on "Finalize week" and on any change to a finalized week. Run as a background task (FastAPI `BackgroundTasks` is enough for MVP); retry with backoff on 429/5xx.
- Keep a `sync_status` per week (`ok` / `pending` / `error` + message) and show it in the UI ("Synced to Google Calendar ✓ 2 min ago").
- Refresh tokens stored encrypted at rest (Fernet key from env). Handle revoked tokens by marking the user "Calendar disconnected" and asking to reconnect.
- All times in `Asia/Tokyo`; send `timeZone` explicitly on events.
- Recommended: extended properties `privateExtendedProperty: shio_entity=meal:<id>` on each event, so events can be re-found if the mapping table is lost.

## 7. Data model (SQLite via SQLAlchemy 2)

```
households        id, name, created_at, settings_json
                  (default_servings=4, dinner_time="18:30", shopping_day="mon",
                   shopping_time="10:00", topup_day="wed", stores=[...])

users             id, household_id → households, email, name, google_sub,
                  google_refresh_token_enc, calendar_id, calendar_connected (bool),
                  created_at

invites           id, household_id, email, token, expires_at, accepted_at

recipes           id, household_id, name, notes, source_url, servings,
                  prep_minutes, tags (json array), archived (bool), created_at

recipe_ingredients id, recipe_id → recipes, name, quantity (decimal, nullable),
                  unit, store (nullable), section, is_fresh (bool), sort_order

pantry_items      id, household_id, name, section, running_low (bool)

weeks             id, household_id, start_date (Monday, unique per household),
                  status ('draft'|'finalized'), finalized_at,
                  sync_status ('ok'|'pending'|'error'), sync_error

meals             id, week_id → weeks, date, slot ('breakfast'|'lunch'|'dinner'),
                  kind ('recipe'|'quick'|'leftovers'|'eating_out'),
                  recipe_id (nullable), title (for quick meals), servings,
                  leftovers_of_meal_id (nullable), notes

shopping_items    id, week_id → weeks, trip ('main'|'topup'), name, quantity, unit,
                  store, section, source ('generated'|'manual'|'pantry'),
                  checked (bool), checked_by_user_id, checked_at

shopping_trips    id, week_id, trip ('main'|'topup'), date, receipt_total_jpy (nullable)

calendar_events   id, user_id → users, entity_type ('meal'|'trip'|'prep'),
                  entity_id, google_event_id, etag, last_synced_at
```

Regenerating the list after edits must **preserve `checked` state and manual items**; only `generated` rows are recomputed (match by normalized name + unit).

## 8. API sketch (FastAPI, `/api` prefix)

```
Auth / household
  GET  /auth/google/login          → redirect to Google consent
  GET  /auth/google/callback       → create/login user, store tokens, set session cookie
  POST /auth/logout
  GET  /me
  POST /household/invites          {email}
  POST /household/invites/{token}/accept
  PATCH /household/settings

Recipes & pantry
  GET/POST        /recipes
  GET/PATCH/DELETE /recipes/{id}
  GET/POST        /pantry
  PATCH/DELETE    /pantry/{id}

Weeks & meals
  GET  /weeks/{start_date}                 → week with meals (creates draft if missing)
  POST /weeks/{start_date}/copy-from/{other_start_date}
  PUT  /weeks/{start_date}/meals/{date}/{slot}
  DELETE /weeks/{start_date}/meals/{date}/{slot}
  POST /weeks/{start_date}/finalize        → generate list + trigger calendar sync

Shopping list
  GET   /weeks/{start_date}/shopping-list?since=<ts>   (cheap polling)
  POST  /weeks/{start_date}/shopping-list/items        (manual item)
  PATCH /shopping-items/{id}                           {checked, quantity, store, trip}
  POST  /weeks/{start_date}/shopping-list/regenerate
  PATCH /shopping-trips/{id}                           {receipt_total_jpy}

Calendar
  GET  /calendar/status
  POST /calendar/connect      → ensures "Shio · Meals" calendar exists
  POST /calendar/resync/{start_date}
```

Session: HTTP-only, secure, SameSite=Lax cookie with a signed session id. No JWTs in localStorage.

## 9. UI (mobile-first)

Screens:

1. **This week** (home) — 7 day cards (Mon–Sun) showing dinner; tap to change. Banner: week status + calendar sync status. Button: *Finalize week*.
2. **Plan next week** — same layout for next week, with a recipe picker (search, tags, "recently cooked", "not cooked in a while"), "Copy last week", Leftovers/Eating-out shortcuts.
3. **Shopping list** — tabs *Monday* / *Top-up*; grouped by store → section; big tap targets to check off; shows who checked what; add-item field at top; optional receipt total at the end of the trip.
4. **Recipes** — list + editor with ingredient rows (name, qty, unit, store, fresh flag).
5. **Pantry** — staples list with "running low" toggles.
6. **Settings** — household members & invite, default times/days, stores list, Google Calendar connect/disconnect.

Interaction details: optimistic updates on check-off; pull-to-refresh; works offline for viewing the list (PWA cache) — offline edits not required in MVP.

## 10. Tech stack (mirror Suna)

| Layer | Choice |
|---|---|
| Backend | Python ≥ 3.12, **FastAPI**, SQLAlchemy 2, Pydantic v2, pydantic-settings, **SQLite**, managed with **uv** |
| Google | `google-auth`, `google-auth-oauthlib`, `google-api-python-client` (or plain `httpx` against the Calendar REST API) |
| Frontend | **React 19**, TypeScript, **Vite**, **Tailwind CSS v4**, **shadcn/ui** (Base UI primitives), **TanStack Query/Router/Table/Form**, **zustand** (local UI state), managed with **pnpm** |
| API types | FastAPI OpenAPI → `openapi.json` → `openapi-typescript` → typed `openapi-fetch` client. **Never hand-write API types** (same rule as Suna) |
| PWA | `vite-plugin-pwa` (manifest, icons, offline cache for the list) |
| Deploy | Docker Compose: uvicorn backend + nginx frontend (static + `/api` proxy), SQLite in `./data/shio.db` bind-mounted |
| Tests | pytest (+ httpx) for backend; mock Google APIs in tests |

Repo layout (same as Suna):

```
backend/app/{api/routes, core, db, models, schemas, services}
backend/scripts/export_openapi.py
backend/tests/
frontend/src/{api, routes, stores, components/ui, components/layout}
data/
Makefile   # backend, frontend, test, types, up, down, logs
```

Env vars:

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | default `sqlite:///<repo>/data/shio.db` |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | OAuth client (Google Cloud project, Calendar API enabled) |
| `OAUTH_REDIRECT_URL` | e.g. `https://shio.<domain>/api/auth/google/callback` |
| `SESSION_SECRET` | signs session cookies |
| `TOKEN_ENCRYPTION_KEY` | Fernet key for refresh tokens |
| `APP_BASE_URL` | used for links in calendar event descriptions |
| `SHIO_PORT` | host port (docker compose), e.g. 3001 (Suna uses 3000) |
| `ANTHROPIC_API_KEY` | Phase 3 only |

## 11. Hosting & access (decision needed)

Both phones need to reach the app outside the home network, and Google OAuth needs an HTTPS redirect URL for non-localhost use. Options:

1. **Tailscale** on the home Mac + both phones, served via Tailscale HTTPS (`*.ts.net`) — private, no public exposure. *Recommended.*
2. Cloudflare Tunnel to the home machine with a custom domain + Cloudflare Access.
3. Small VPS.

The Google OAuth app can stay in **Testing** mode with both of our accounts added as test users (no Google verification needed). Note: testing-mode refresh tokens expire after 7 days for sensitive scopes — if that becomes annoying, publish the app as "internal/in production" for personal use or re-consent weekly; implement graceful reconnect either way.

## 12. Open questions

1. Hosting option (§11).
2. Do we also want lunch/breakfast planning, or dinner only? (MVP: dinner only, others behind a setting.)
3. Should the Monday shopping event be in both calendars or only the person who shops?
4. Store list and default store per ingredient — start with: AEON, Gyomu Super, OK, Costco, Ito-Yokado, Other.
5. Phase 2: read Suna's SQLite directly (same machine) or add a small read-only endpoint to Suna's API? (Preferred: Suna API endpoint `GET /api/analytics/groceries?from&to`.)

## 13. Milestones for the implementing agent

1. **Scaffold** — repo layout, Makefile, uv/pnpm projects, Docker Compose, health endpoint, OpenAPI → TS type generation working end-to-end.
2. **Auth & household** — Google Sign-In, session cookie, household create, partner invite.
3. **Recipes & pantry** — CRUD + UI.
4. **Week planner** — week view, meal slots, copy last week, finalize.
5. **Shopping list** — generation/aggregation (unit-aware, pantry subtraction), store grouping, trips, live check-off with polling, regenerate preserving checks.
6. **Google Calendar sync** — create "Shio · Meals" calendar, idempotent upsert/delete, status UI, retries, reconnect flow.
7. **PWA & polish** — manifest/icons, offline list viewing, mobile UX pass.
8. **Phase 2** — Suna grocery-spend link and metrics dashboard.

Acceptance for MVP: both of us can sign in, plan next week on Sunday, finalize, see dinners and the Monday shopping event appear in our Google Calendars, and check off the list together in the store on Monday.
