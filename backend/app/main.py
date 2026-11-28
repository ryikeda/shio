from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import api_router
from app.core.config import get_settings
from app.db.base import Base
from app.db.session import engine
from app.schemas import HealthStatus


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Idempotent; safe against an existing database
    import app.models  # noqa: F401  (register tables on the metadata)

    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_prefix)

    @app.get("/health", response_model=HealthStatus, tags=["health"])
    def health() -> HealthStatus:
        return HealthStatus(status="ok")

    return app


app = create_app()
