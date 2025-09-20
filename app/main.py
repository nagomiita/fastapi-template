"""FastAPI application main module."""

import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import health, users
from app.core.config import settings
from app.models.schemas import ErrorResponse, StandardResponse

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper()),
    format=settings.log_format,
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager.

    Args:
        app: FastAPI application instance

    Yields:
        None
    """
    # Startup
    logger.info("Starting up FastAPI application")
    logger.info("Environment: %s", settings.env)
    logger.info("Debug mode: %s", settings.debug)
    logger.info("Running in Lambda: %s", settings.is_lambda)

    yield

    # Shutdown
    logger.info("Shutting down FastAPI application")


def create_app() -> FastAPI:
    """Create and configure FastAPI application.

    Returns:
        Configured FastAPI application
    """
    # Get documentation URLs based on environment
    docs_config = settings.setup_docs_urls()

    # Pass only valid documentation URL keyword arguments to FastAPI
    app = FastAPI(
        title=settings.app_name,
        description="FastAPI Template with Lambda Web Adapter support",
        version=settings.app_version,
        debug=settings.debug,
        root_path=settings.root_path,
        lifespan=lifespan,
        docs_url=docs_config.get("docs_url"),
        redoc_url=docs_config.get("redoc_url"),
        openapi_url=docs_config.get("openapi_url"),
    )

    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.backend_cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(
        health.router,
        prefix=settings.api_prefix,
        tags=["health"],
    )
    app.include_router(
        users.router,
        prefix=settings.api_prefix,
        tags=["users"],
    )

    # Root endpoint
    @app.get("/", response_model=StandardResponse[dict[str, str]])
    async def root() -> StandardResponse[dict[str, str]]:
        """Root endpoint.

        Returns:
            Welcome message
        """
        return StandardResponse(
            status="success",
            data={
                "name": settings.app_name,
                "version": settings.app_version,
                "environment": settings.env,
                "docs_url": f"{settings.root_path}/docs"
                if not settings.is_production
                else "",
            },
            message="FastAPI Template is running",
        )

    # Global exception handler
    @app.exception_handler(HTTPException)
    async def http_exception_handler(
        request: Request, exc: HTTPException
    ) -> JSONResponse:
        """Handle HTTP exceptions.

        Args:
            request: Request object
            exc: HTTP exception

        Returns:
            JSON error response
        """
        logger.warning(
            "HTTP exception: %s %s - %s: %s",
            request.method,
            request.url,
            exc.status_code,
            exc.detail,
        )

        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error=exc.__class__.__name__,
                message=exc.detail,
                details={"status_code": exc.status_code},
            ).model_dump(),
        )

    # Global unhandled exception handler
    @app.exception_handler(Exception)
    async def general_exception_handler(
        request: Request, exc: Exception
    ) -> JSONResponse:
        """Handle unhandled exceptions.

        Args:
            request: Request object
            exc: Exception

        Returns:
            JSON error response
        """
        logger.error(
            "Unhandled exception: %s %s - %s: %s",
            request.method,
            request.url,
            exc.__class__.__name__,
            str(exc),
            exc_info=True,
        )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                error="InternalServerError",
                message="An unexpected error occurred"
                if settings.is_production
                else str(exc),
                details=None
                if settings.is_production
                else {"exception_type": exc.__class__.__name__},
            ).model_dump(),
        )

    return app


# Create the application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )
