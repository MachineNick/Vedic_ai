"""
Routes package for Vedic AI backend.
Contains FastAPI route definitions.
"""

from .training_routes import router as training_router
from .inference_routes import router as inference_router
from .health_routes import router as health_router

__all__ = ["training_router", "inference_router", "health_router"]
