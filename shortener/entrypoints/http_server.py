from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from shortener.db.connections.postgres import Postgres
from shortener.di import di
from shortener.domain.internal.errors.registry import DEFAULT_EXCEPTION_HANDLERS
from shortener.domain.internal.metrics.instrumentator import MetricsInstrumentator
from shortener.entrypoints.routes.router import api_router
from shortener.settings import (
    AppSettings,
    get_settings,
)


settings: AppSettings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    di.resolve(Postgres)
    yield


def create_app(app_settings: AppSettings) -> FastAPI:
    app = FastAPI(
        title=app_settings.app_name,
        docs_url='/docs',
        default_response_class=ORJSONResponse,
    )
    app.include_router(api_router)

    metrics = di.resolve(MetricsInstrumentator)

    for exc_handler in DEFAULT_EXCEPTION_HANDLERS:
        app.add_exception_handler(exc_handler.exc, exc_handler.exc_handler)

    metrics.setup(app=app, app_name=app_settings.app_name)
    return app


app: FastAPI = create_app(settings)
