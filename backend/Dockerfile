# ── Build: resolve and install dependencies with uv ─────────────────────────
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim AS builder

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# ── Runtime: slim image, non-root, venv only ─────────────────────────────────
FROM python:3.12-slim-bookworm

RUN useradd --create-home shio && mkdir -p /data && chown shio:shio /data

WORKDIR /app
COPY --from=builder /app/.venv /app/.venv
COPY app ./app

ENV PATH="/app/.venv/bin:$PATH" \
    DATABASE_URL="sqlite:////data/shio.db" \
    PYTHONUNBUFFERED=1

USER shio
VOLUME /data
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
