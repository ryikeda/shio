# Shio

Weekly meal planner and shared shopping list for our household — plan dinners together
on the weekend, shop once on Monday, sync to Google Calendar. See `DESIGN.md` for the
full design doc (motivation, data model, API, milestones).

## Stack

| Layer     | Tech                                                                    |
| --------- | ----------------------------------------------------------------------- |
| Backend   | FastAPI · SQLAlchemy 2 · Pydantic v2 · SQLite · managed with **uv**     |
| Frontend  | React 19 · TypeScript · Vite · Tailwind CSS v4 · shadcn/ui (Base UI) · TanStack Query/Router/Table/Form · zustand · managed with **pnpm** |
| API types | OpenAPI schema exported from FastAPI → `openapi-typescript` → fully typed `openapi-fetch` client (no hand-written API types) |
| Deploy    | Docker Compose: uvicorn container + nginx container (static assets, `/api` + `/health` proxy) |

## Layout

```
backend/
  app/
    api/routes/   # thin HTTP endpoints, one module per resource
    core/         # settings (pydantic-settings, env-driven)
    db/           # engine / session / declarative base
    models/       # SQLAlchemy models
    schemas/      # Pydantic request/response contracts (source of frontend types)
    services/     # domain logic (shopping-list aggregation, calendar sync, ...)
  scripts/export_openapi.py
  tests/
frontend/
  src/
    api/          # generated schema.d.ts + typed client
    routes/       # TanStack Router file-based routes
    components/   # layout + shadcn/ui components
    stores/       # zustand UI state
data/             # SQLite database (bind-mounted into the backend container)
```

## Development

```bash
make backend    # API on :8000 (uv run uvicorn, auto-reload)
make frontend   # Vite on :5173, proxies /api and /health → :8000
make test       # backend pytest suite
```

Requires [uv](https://docs.astral.sh/uv/) and [pnpm](https://pnpm.io/) (Node ≥ 22).
First run: `cd backend && uv sync` and `cd frontend && pnpm install`.

## Type generation

Frontend API types are **generated, never written by hand**. After changing any
Pydantic schema or route:

```bash
make types      # backend OpenAPI → openapi.json → src/api/schema.d.ts
```

`src/api/client.ts` wraps the schema with `openapi-fetch`, so paths, params,
request bodies, and responses are all compile-time checked against the backend.

Note: `openapi-typescript` currently requires TypeScript ^5.x (it uses the old
`ts.factory` compiler API, which TypeScript 7's rewritten compiler dropped) — the
frontend pins `typescript@5.9.3` for this reason, separate from whatever TS version
your editor uses.

## Production

```bash
cp .env.example .env   # set SHIO_PORT if you want something other than 3001
make up                 # build + start on http://localhost:3001
```

The SQLite database lives in `./data/shio.db` on the host and is bind-mounted
into the backend container, so `docker compose down` never loses data.

## Configuration (env)

| Variable               | Default                          | Purpose                                                |
| ---------------------- | --------------------------------- | ------------------------------------------------------- |
| `DATABASE_URL`         | `sqlite:///<repo>/data/shio.db`   | SQLAlchemy URL                                           |
| `SHIO_PORT`            | `3001`                            | Host port (docker compose)                               |
| `GOOGLE_CLIENT_ID`     | —                                 | Google OAuth client (Cloud project, Calendar API on)     |
| `GOOGLE_CLIENT_SECRET` | —                                 | Google OAuth client secret                               |
| `OAUTH_REDIRECT_URL`   | —                                 | Must exactly match the redirect URI in the OAuth client  |
| `SESSION_SECRET`       | —                                 | Signs session cookies and OAuth `state` (itsdangerous)   |
| `TOKEN_ENCRYPTION_KEY` | —                                 | Fernet key; encrypts Google refresh tokens at rest       |
| `APP_BASE_URL`         | `http://localhost:5173`          | Redirect target after login; base for invite links        |

Without the Google/session vars set, everything except sign-in works; hitting
`/api/auth/google/login` returns a clean `503` rather than crashing.

## Milestones

See `DESIGN.md` §13. Current status: **M2 — Auth & household**. Google Sign-In
(session cookie, encrypted refresh token), automatic household creation for the
first user, and partner invites (create → accept, tied through the OAuth
`state` param) are all implemented and tested (mocking the Google calls — no
real network access needed to run the suite).
