from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes.appointments import router as appointments_router
from app.api.routes.business import router as business_router
from app.api.routes.conversation import router as conversation_router
from app.api.routes.health import router as health_router
from app.api.routes.realtime import router as realtime_router
from app.api.routes.tools import router as tools_router
from app.core.config import get_settings
from app.core.errors import AppError
from app.domain.tools import ErrorResponse


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version=settings.app_version)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.exception_handler(AppError)
    async def app_error_handler(_: object, exc: AppError) -> JSONResponse:
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(error=exc.code, message=exc.message).model_dump(),
        )

    app.include_router(health_router)
    app.include_router(business_router)
    app.include_router(appointments_router)
    app.include_router(tools_router)
    app.include_router(realtime_router)
    app.include_router(conversation_router)
    return app


app = create_app()