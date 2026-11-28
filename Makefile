.PHONY: backend frontend test types build up down logs

# ── Development ───────────────────────────────────────────────────────────────

backend: ## Run the API with auto-reload on :8000
	cd backend && uv run uvicorn app.main:app --reload --port 8000

frontend: ## Run the Vite dev server on :5173 (proxies /api, /health → :8000)
	cd frontend && pnpm dev

test: ## Backend test suite
	cd backend && uv run pytest -q

# ── Type generation (backend OpenAPI → frontend TypeScript) ──────────────────

types: ## Regenerate openapi.json and src/api/schema.d.ts
	cd backend && uv run python scripts/export_openapi.py ../openapi.json
	cd frontend && pnpm generate:api

# ── Production (Docker) ───────────────────────────────────────────────────────

build: ## Build both images
	docker compose build

up: ## Start the stack on :3001 (data persisted in ./data)
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f
