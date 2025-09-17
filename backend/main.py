"""
Main FastAPI application for Vedic AI backend.
"""

import os
import sys
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from config.settings import get_settings
from database.connection import create_tables
from utils.logger import setup_logger, get_logger
from routes import training_router, inference_router, health_router

# Add the backend directory to Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

# Setup logging
setup_logger()
logger = get_logger("main")

# Get settings
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Vedic AI backend...")
    
    try:
        # Create database tables
        create_tables()
        logger.info("Database tables created/verified")
        
        # Create necessary directories
        os.makedirs(settings.model.path, exist_ok=True)
        os.makedirs(settings.model.tokenizer_path, exist_ok=True)
        os.makedirs("logs", exist_ok=True)
        os.makedirs("data", exist_ok=True)
        logger.info("Directories created/verified")
        
        logger.info("Vedic AI backend started successfully")
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Vedic AI backend...")


# Create FastAPI application
app = FastAPI(
    title="Vedic AI Backend",
    description="A comprehensive backend system for Vedic AI with LLM trained on Vedic texts and scriptures",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.api.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["*"]  # Configure appropriately for production
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": str(exc) if settings.debug else "An unexpected error occurred"
        }
    )


# Include routers
app.include_router(health_router)
app.include_router(inference_router)
app.include_router(training_router)


# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Vedic AI Backend API",
        "version": "1.0.0",
        "description": "A comprehensive backend system for Vedic AI with LLM trained on Vedic texts and scriptures",
        "docs_url": "/docs",
        "health_url": "/api/health",
        "endpoints": {
            "inference": "/api/predict",
            "training": "/api/training/start",
            "health": "/api/health",
            "topics": "/api/topics",
            "search": "/api/search",
            "history": "/api/history",
            "feedback": "/api/feedback"
        }
    }


# Health check endpoint
@app.get("/health")
async def health():
    """Simple health check."""
    return {"status": "healthy", "service": "vedic-ai-backend"}


if __name__ == "__main__":
    import uvicorn
    
    # Run the application
    uvicorn.run(
        "main:app",
        host=settings.api.host,
        port=settings.api.port,
        reload=settings.debug,
        log_level=settings.logging.level.lower(),
        access_log=True
    )
