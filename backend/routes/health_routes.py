"""
Health check and system status routes.
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional
from database.connection import get_db, engine
from sqlalchemy.orm import Session
from sqlalchemy import text
from config.settings import get_settings
from utils.logger import get_logger
import torch
import psutil
import os

logger = get_logger("health_routes")
router = APIRouter(prefix="/api/health", tags=["health"])


class HealthStatus(BaseModel):
    """Health status model."""
    status: str
    timestamp: str
    version: str
    uptime: Optional[str] = None


class SystemStatus(BaseModel):
    """System status model."""
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    gpu_available: bool
    gpu_memory: Optional[float] = None


class DatabaseStatus(BaseModel):
    """Database status model."""
    connected: bool
    version: Optional[str] = None
    tables_count: Optional[int] = None
    error: Optional[str] = None


@router.get("/", response_model=HealthStatus)
async def health_check() -> HealthStatus:
    """
    Basic health check endpoint.
    
    Returns:
        Health status
    """
    import datetime
    
    return HealthStatus(
        status="healthy",
        timestamp=datetime.datetime.utcnow().isoformat(),
        version="1.0.0"
    )


@router.get("/detailed")
async def detailed_health_check() -> Dict[str, Any]:
    """
    Detailed health check with system information.
    
    Returns:
        Detailed health information
    """
    import datetime
    
    health_info = {
        "status": "healthy",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "components": {}
    }
    
    # Check database
    try:
        db_status = await check_database_health()
        health_info["components"]["database"] = db_status
    except Exception as e:
        health_info["components"]["database"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_info["status"] = "degraded"
    
    # Check model availability
    try:
        model_status = await check_model_health()
        health_info["components"]["model"] = model_status
    except Exception as e:
        health_info["components"]["model"] = {
            "status": "unhealthy",
            "error": str(e)
        }
        health_info["status"] = "degraded"
    
    # Check system resources
    try:
        system_status = await check_system_health()
        health_info["components"]["system"] = system_status
    except Exception as e:
        health_info["components"]["system"] = {
            "status": "unhealthy",
            "error": str(e)
        }
    
    return health_info


@router.get("/database", response_model=DatabaseStatus)
async def check_database_health() -> DatabaseStatus:
    """
    Check database connectivity and status.
    
    Returns:
        Database status
    """
    try:
        # Test database connection
        with engine.connect() as connection:
            result = connection.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            
            # Count tables
            result = connection.execute(text("""
                SELECT COUNT(*) 
                FROM information_schema.tables 
                WHERE table_schema = 'public'
            """))
            tables_count = result.fetchone()[0]
        
        return DatabaseStatus(
            connected=True,
            version=version,
            tables_count=tables_count
        )
        
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        return DatabaseStatus(
            connected=False,
            error=str(e)
        )


@router.get("/system", response_model=SystemStatus)
async def check_system_health() -> SystemStatus:
    """
    Check system resource usage.
    
    Returns:
        System status
    """
    try:
        # CPU usage
        cpu_usage = psutil.cpu_percent(interval=1)
        
        # Memory usage
        memory = psutil.virtual_memory()
        memory_usage = memory.percent
        
        # Disk usage
        disk = psutil.disk_usage('/')
        disk_usage = (disk.used / disk.total) * 100
        
        # GPU availability
        gpu_available = torch.cuda.is_available()
        gpu_memory = None
        
        if gpu_available:
            gpu_memory = torch.cuda.get_device_properties(0).total_memory / (1024**3)  # GB
        
        return SystemStatus(
            cpu_usage=cpu_usage,
            memory_usage=memory_usage,
            disk_usage=disk_usage,
            gpu_available=gpu_available,
            gpu_memory=gpu_memory
        )
        
    except Exception as e:
        logger.error(f"System health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model")
async def check_model_health() -> Dict[str, Any]:
    """
    Check model availability and status.
    
    Returns:
        Model status
    """
    try:
        settings = get_settings()
        
        model_status = {
            "status": "unknown",
            "model_path": settings.model.path,
            "tokenizer_path": settings.model.tokenizer_path,
            "model_exists": False,
            "tokenizer_exists": False,
            "config": {
                "vocab_size": settings.model.vocab_size,
                "max_length": settings.model.max_length,
                "hidden_size": settings.model.hidden_size,
                "num_layers": settings.model.num_layers,
                "num_attention_heads": settings.model.num_attention_heads
            }
        }
        
        # Check if model files exist
        if os.path.exists(settings.model.path):
            model_status["model_exists"] = True
            
            # Try to load model
            try:
                from models.vedic_gpt import VedicGPT
                model = VedicGPT.from_pretrained(settings.model.path)
                model_status["status"] = "healthy"
                model_status["model_loaded"] = True
            except Exception as e:
                model_status["status"] = "unhealthy"
                model_status["model_load_error"] = str(e)
        else:
            model_status["status"] = "not_found"
        
        # Check if tokenizer exists
        if os.path.exists(settings.model.tokenizer_path):
            model_status["tokenizer_exists"] = True
            
            # Try to load tokenizer
            try:
                from utils.tokenizer import VedicTokenizer
                tokenizer = VedicTokenizer()
                tokenizer.load_tokenizer()
                model_status["tokenizer_loaded"] = True
            except Exception as e:
                model_status["tokenizer_load_error"] = str(e)
        
        return model_status
        
    except Exception as e:
        logger.error(f"Model health check failed: {e}")
        return {
            "status": "error",
            "error": str(e)
        }


@router.get("/ready")
async def readiness_check() -> Dict[str, str]:
    """
    Kubernetes-style readiness check.
    
    Returns:
        Readiness status
    """
    try:
        # Check if all critical components are ready
        db_status = await check_database_health()
        model_status = await check_model_health()
        
        if not db_status.connected:
            raise HTTPException(status_code=503, detail="Database not ready")
        
        if model_status.get("status") not in ["healthy", "not_found"]:
            raise HTTPException(status_code=503, detail="Model not ready")
        
        return {"status": "ready"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {e}")
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/live")
async def liveness_check() -> Dict[str, str]:
    """
    Kubernetes-style liveness check.
    
    Returns:
        Liveness status
    """
    return {"status": "alive"}


@router.get("/metrics")
async def get_metrics() -> Dict[str, Any]:
    """
    Get system metrics for monitoring.
    
    Returns:
        System metrics
    """
    try:
        # System metrics
        system_status = await check_system_health()
        
        # Database metrics
        db_status = await check_database_health()
        
        # Model metrics
        model_status = await check_model_health()
        
        metrics = {
            "system": {
                "cpu_usage_percent": system_status.cpu_usage,
                "memory_usage_percent": system_status.memory_usage,
                "disk_usage_percent": system_status.disk_usage,
                "gpu_available": system_status.gpu_available,
                "gpu_memory_gb": system_status.gpu_memory
            },
            "database": {
                "connected": db_status.connected,
                "tables_count": db_status.tables_count
            },
            "model": {
                "status": model_status.get("status", "unknown"),
                "model_exists": model_status.get("model_exists", False),
                "tokenizer_exists": model_status.get("tokenizer_exists", False)
            }
        }
        
        return metrics
        
    except Exception as e:
        logger.error(f"Failed to get metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
