"""FastAPI 애플리케이션 진입점."""

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.router import apiRouter
from app.core.config import settings
from app.core.swagger import getSwaggerOptions


def createApp() -> FastAPI:
    app = FastAPI(**getSwaggerOptions(settings))
    app.include_router(apiRouter, prefix=settings.apiPrefix)

    if settings.swaggerEnabled:

        @app.get("/", include_in_schema=False)
        def redirectToDocs() -> RedirectResponse:
            """루트(/)로 접속하면 Swagger UI로 이동한다."""
            return RedirectResponse(url=settings.docsUrl)

    return app


app = createApp()
