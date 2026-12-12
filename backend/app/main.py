
from email.mime import application
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.database.base import Base
from app.database.session import engine

# Import all database models
import app.models

# Import API routers
from app.api.routes.auth import router as auth_router
from app.api.routes.health import router as health_router
from app.api.routes.documents import router as documents_router
from app.api.routes.sharing import router as sharing_router
from app.api.routes.audit import router as audit_router
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("trustvault")


@asynccontextmanager
async def lifespan(application: FastAPI):

    logger.info("TrustVault backend starting")

    # Create database tables during local development
    if settings.ENVIRONMENT == "development":
        Base.metadata.create_all(bind=engine)

    yield

    logger.info("TrustVault backend shutting down")


def create_application() -> FastAPI:

    application = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "Secure document sharing with "
            "server-side authorization and "
            "tamper-evident audit logging."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.FRONTEND_ORIGIN],
        allow_credentials=True,
        allow_methods=[
            "GET",
            "POST",
            "PUT",
            "PATCH",
            "DELETE"
        ],
        allow_headers=[
            "Content-Type",
            "X-CSRF-Token"
        ]
    )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(
        request: Request,
        exception: Exception
    ):
        logger.exception(
            "Unexpected error on %s %s",
            request.method,
            request.url.path
        )

        return JSONResponse(
            status_code=500,
            content={
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred."
            }
        )

    # Register health endpoint
    application.include_router(
        health_router,
        prefix="/api/v1"
    )
    application.include_router(
    documents_router,
    prefix="/api/v1"
    )

    # Register authentication endpoints
    application.include_router(
        auth_router,
        prefix="/api/v1"
    )
    application.include_router(sharing_router, prefix="/api/v1")
    application.include_router(audit_router, prefix="/api/v1")
    return application

app = create_application()
