"""CSMS Backend - FastAPI Application Entry Point"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.exceptions import APIException
from app.api import routes
from app.db.init import init_db

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager for startup/shutdown."""
    # Startup
    logger.info("Starting CSMS Backend...")
    init_db()
    logger.info("Database initialized successfully")
    yield
    # Shutdown
    logger.info("Shutting down CSMS Backend")


app = FastAPI(
    title="CSMS API",
    description="College Schedule Management System API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=settings.CORS_ALLOW_CREDENTIALS,
    allow_methods=settings.CORS_ALLOW_METHODS,
    allow_headers=settings.CORS_ALLOW_HEADERS,
)

app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=settings.ALLOWED_HOSTS,
)


# Exception handlers
@app.exception_handler(APIException)
async def api_exception_handler(request, exc: APIException):
    """Handle custom API exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error_code,
            "message": exc.message,
            "details": exc.details,
        },
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc: Exception):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred",
        },
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "CSMS API",
        "version": "1.0.0",
    }


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "College Schedule Management System",
        "version": "1.0.0",
        "docs_url": "/docs",
        "redoc_url": "/redoc",
        "openapi_url": "/openapi.json",
    }


# Include API routes
app.include_router(routes.auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(routes.users.router, prefix="/api/v1/users", tags=["Users"])
app.include_router(routes.instructors.router, prefix="/api/v1/instructors", tags=["Instructors"])
app.include_router(routes.programs.router, prefix="/api/v1/programs", tags=["Programs"])
app.include_router(routes.courses.router, prefix="/api/v1/courses", tags=["Courses"])
app.include_router(routes.sections.router, prefix="/api/v1/sections", tags=["Sections"])
app.include_router(routes.rooms.router, prefix="/api/v1/rooms", tags=["Rooms"])
app.include_router(routes.buildings.router, prefix="/api/v1/buildings", tags=["Buildings"])
app.include_router(routes.time_slots.router, prefix="/api/v1/time-slots", tags=["Time Slots"])
app.include_router(routes.semesters.router, prefix="/api/v1/semesters", tags=["Semesters"])
app.include_router(routes.schedules.router, prefix="/api/v1/schedules", tags=["Schedules"])
app.include_router(routes.conflicts.router, prefix="/api/v1/conflicts", tags=["Conflicts"])
app.include_router(routes.reports.router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(routes.settings.router, prefix="/api/v1/settings", tags=["Settings"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
