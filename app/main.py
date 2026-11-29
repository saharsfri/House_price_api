import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.config import Settings, get_settings
from app.model_service import ModelService
from app.routers import health, predict


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )
    logger = logging.getLogger("app")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        # Runs once at startup: load the model into memory.
        service = ModelService(settings.model_path, settings.metadata_path)
        try:
            service.load()
        except FileNotFoundError as exc:
            logger.error(str(exc))
        app.state.model_service = service
        yield
        # Runs once at shutdown.
        logger.info("Shutting down")

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Predict California median house values with a scikit-learn model.",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def add_process_time(request: Request, call_next):
        start = time.perf_counter()
        response = await call_next(request)
        elapsed_ms = (time.perf_counter() - start) * 1000
        response.headers["X-Process-Time-ms"] = f"{elapsed_ms:.2f}"
        logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
        )
        return response

    @app.get("/", tags=["root"])
    def root() -> dict[str, str]:
        return {"message": f"Welcome to {settings.app_name}", "docs": "/docs"}

    app.include_router(health.router)
    app.include_router(predict.router)
    return app


app = create_app()
