import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.core.exceptions import NeedMintError
from app.core.security import SECURITY_HEADERS
from app.core.logging_config import setup_logging

# Initialize settings and logs
settings = get_settings()
setup_logging(settings.log_level)
logger = logging.getLogger("needmint")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Ensure file structure exists
    logger.info("Initializing storage paths...")
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.raw_dir.mkdir(parents=True, exist_ok=True)
    settings.processed_dir.mkdir(parents=True, exist_ok=True)
    settings.jobs_dir.mkdir(parents=True, exist_ok=True)
    settings.results_dir.mkdir(parents=True, exist_ok=True)
    settings.reports_dir.mkdir(parents=True, exist_ok=True)
    settings.vector_index_dir.mkdir(parents=True, exist_ok=True)
    logger.info("Startup complete. Storage directories ready.")
    yield
    # Shutdown: Cleanups if any
    logger.info("Shutdown completed.")


app = FastAPI(
    title="NeedMint AI API",
    version="1.0.0",
    description="Evidence-Backed Unmet Demand Discovery",
    lifespan=lifespan
)

# 1. CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 2. Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    for header, value in SECURITY_HEADERS.items():
        response.headers[header] = value
    return response


# 3. Exception Handling (Sanitized exceptions in production)
@app.exception_handler(NeedMintError)
async def custom_error_handler(request: Request, exc: NeedMintError):
    logger.error(f"NeedMint Exception: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Request Validation Error: {exc.errors()}")
    # Mask actual details if needed, but return friendly details
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={"detail": "Invalid inputs received.", "errors": exc.errors()}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled Exception: {str(exc)}")
    # Hide traceback in production (non-demo) environment
    detail_msg = "An unexpected server error occurred."
    if settings.demo_mode:
        detail_msg += f" Details: {str(exc)}"
        
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": detail_msg}
    )


# 4. Include Routers
from app.api.routes_health import router as health_router
from app.api.routes_upload import router as upload_router
from app.api.routes_analysis import router as analysis_router
from app.api.routes_opportunities import router as opportunities_router
from app.api.routes_rag import router as rag_router
from app.api.routes_agents import router as agents_router
from app.api.routes_reports import router as reports_router

app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(analysis_router, prefix="/api", tags=["Analysis"])
app.include_router(opportunities_router, prefix="/api", tags=["Opportunities"])
app.include_router(rag_router, prefix="/api", tags=["RAG"])
app.include_router(agents_router, prefix="/api", tags=["Agents"])
app.include_router(reports_router, prefix="/api", tags=["Reports"])
