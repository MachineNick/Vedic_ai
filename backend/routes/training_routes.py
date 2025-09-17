"""
FastAPI routes for Vedic AI training.
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from controllers.training_controller import TrainingController
from utils.logger import get_logger
import os
import asyncio

logger = get_logger("training_routes")
router = APIRouter(prefix="/api/training", tags=["training"])

# Global training controller instance
training_controller = None


def get_training_controller() -> TrainingController:
    """Get training controller instance."""
    global training_controller
    if training_controller is None:
        training_controller = TrainingController()
    return training_controller


# Pydantic models
class TrainingRequest(BaseModel):
    """Request model for training."""
    data_path: str = Field(..., description="Path to training data")
    resume_from_checkpoint: Optional[str] = Field(None, description="Path to checkpoint to resume from")
    config_overrides: Optional[Dict[str, Any]] = Field(None, description="Configuration overrides")


class TrainingStatus(BaseModel):
    """Model for training status."""
    status: str = Field(..., description="Training status")
    current_epoch: Optional[int] = Field(None, description="Current epoch")
    current_step: Optional[int] = Field(None, description="Current step")
    loss: Optional[float] = Field(None, description="Current loss")
    perplexity: Optional[float] = Field(None, description="Current perplexity")
    progress_percentage: Optional[float] = Field(None, description="Training progress percentage")
    estimated_time_remaining: Optional[str] = Field(None, description="Estimated time remaining")


class TrainingResult(BaseModel):
    """Model for training results."""
    status: str = Field(..., description="Training status")
    model_path: Optional[str] = Field(None, description="Path to trained model")
    evaluation_results: Optional[Dict[str, Any]] = Field(None, description="Evaluation results")
    error: Optional[str] = Field(None, description="Error message if training failed")


# Global training state
training_state = {
    "is_training": False,
    "status": "idle",
    "progress": 0.0,
    "current_epoch": 0,
    "current_step": 0,
    "loss": None,
    "perplexity": None,
    "error": None
}


async def run_training_async(
    data_path: str,
    resume_from_checkpoint: Optional[str] = None,
    config_overrides: Optional[Dict[str, Any]] = None
) -> None:
    """
    Run training asynchronously.
    
    Args:
        data_path: Path to training data
        resume_from_checkpoint: Path to checkpoint to resume from
        config_overrides: Configuration overrides
    """
    global training_state
    
    try:
        training_state["is_training"] = True
        training_state["status"] = "training"
        training_state["error"] = None
        
        logger.info("Starting training process")
        
        # Get training controller
        controller = get_training_controller()
        
        # Apply configuration overrides if provided
        if config_overrides:
            for key, value in config_overrides.items():
                if hasattr(controller.settings.training, key):
                    setattr(controller.settings.training, key, value)
        
        # Run training
        result = controller.train(
            data_path=data_path,
            resume_from_checkpoint=resume_from_checkpoint
        )
        
        if result["status"] == "success":
            training_state["status"] = "completed"
            training_state["progress"] = 100.0
            logger.info("Training completed successfully")
        else:
            training_state["status"] = "failed"
            training_state["error"] = result.get("error", "Unknown error")
            logger.error(f"Training failed: {training_state['error']}")
            
    except Exception as e:
        training_state["status"] = "failed"
        training_state["error"] = str(e)
        logger.error(f"Training process failed: {e}")
    finally:
        training_state["is_training"] = False


@router.post("/start", response_model=Dict[str, str])
async def start_training(
    request: TrainingRequest,
    background_tasks: BackgroundTasks
) -> Dict[str, str]:
    """
    Start training the Vedic GPT model.
    
    Args:
        request: Training request
        background_tasks: Background tasks
        
    Returns:
        Success message
    """
    global training_state
    
    if training_state["is_training"]:
        raise HTTPException(status_code=400, detail="Training is already in progress")
    
    # Validate data path
    if not os.path.exists(request.data_path):
        raise HTTPException(status_code=400, detail=f"Data path does not exist: {request.data_path}")
    
    # Validate checkpoint path if provided
    if request.resume_from_checkpoint and not os.path.exists(request.resume_from_checkpoint):
        raise HTTPException(status_code=400, detail=f"Checkpoint path does not exist: {request.resume_from_checkpoint}")
    
    # Start training in background
    background_tasks.add_task(
        run_training_async,
        request.data_path,
        request.resume_from_checkpoint,
        request.config_overrides
    )
    
    logger.info(f"Training started with data path: {request.data_path}")
    
    return {"message": "Training started successfully"}


@router.get("/status", response_model=TrainingStatus)
async def get_training_status() -> TrainingStatus:
    """
    Get current training status.
    
    Returns:
        Training status information
    """
    global training_state
    
    return TrainingStatus(
        status=training_state["status"],
        current_epoch=training_state["current_epoch"],
        current_step=training_state["current_step"],
        loss=training_state["loss"],
        perplexity=training_state["perplexity"],
        progress_percentage=training_state["progress"],
        estimated_time_remaining=None  # TODO: Implement time estimation
    )


@router.post("/stop")
async def stop_training() -> Dict[str, str]:
    """
    Stop the current training process.
    
    Returns:
        Success message
    """
    global training_state
    
    if not training_state["is_training"]:
        raise HTTPException(status_code=400, detail="No training in progress")
    
    # Set stop flag (actual implementation would need to handle this properly)
    training_state["status"] = "stopping"
    training_state["is_training"] = False
    
    logger.info("Training stop requested")
    
    return {"message": "Training stop requested"}


@router.get("/checkpoints")
async def list_checkpoints() -> Dict[str, Any]:
    """
    List available model checkpoints.
    
    Returns:
        List of available checkpoints
    """
    from config.settings import get_settings
    
    settings = get_settings()
    checkpoint_dir = f"{settings.model.path}/checkpoints"
    
    checkpoints = []
    
    if os.path.exists(checkpoint_dir):
        for item in os.listdir(checkpoint_dir):
            item_path = os.path.join(checkpoint_dir, item)
            if os.path.isdir(item_path):
                # Get checkpoint info
                checkpoint_info = {
                    "name": item,
                    "path": item_path,
                    "size": sum(
                        os.path.getsize(os.path.join(dirpath, filename))
                        for dirpath, dirnames, filenames in os.walk(item_path)
                        for filename in filenames
                    )
                }
                checkpoints.append(checkpoint_info)
    
    return {
        "checkpoints": checkpoints,
        "total_count": len(checkpoints)
    }


@router.get("/logs")
async def get_training_logs(
    limit: int = 100,
    level: Optional[str] = None
) -> Dict[str, Any]:
    """
    Get training logs.
    
    Args:
        limit: Maximum number of log entries
        level: Log level filter (optional)
        
    Returns:
        Training logs
    """
    from config.settings import get_settings
    
    settings = get_settings()
    log_file = settings.logging.file
    
    logs = []
    
    if os.path.exists(log_file):
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
                # Filter by level if specified
                if level:
                    lines = [line for line in lines if level.upper() in line]
                
                # Get last N lines
                logs = lines[-limit:] if len(lines) > limit else lines
                
        except Exception as e:
            logger.error(f"Failed to read log file: {e}")
    
    return {
        "logs": logs,
        "total_count": len(logs),
        "level_filter": level
    }


@router.post("/validate-data")
async def validate_training_data(
    data_path: str
) -> Dict[str, Any]:
    """
    Validate training data before starting training.
    
    Args:
        data_path: Path to training data
        
    Returns:
        Validation results
    """
    validation_results = {
        "valid": False,
        "issues": [],
        "statistics": {}
    }
    
    try:
        if not os.path.exists(data_path):
            validation_results["issues"].append(f"Data path does not exist: {data_path}")
            return validation_results
        
        # Check file format
        if data_path.endswith('.txt'):
            with open(data_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                validation_results["statistics"]["total_lines"] = len(lines)
                validation_results["statistics"]["total_chars"] = sum(len(line) for line in lines)
                
        elif data_path.endswith('.json'):
            import json
            with open(data_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    validation_results["statistics"]["total_entries"] = len(data)
                elif isinstance(data, dict):
                    validation_results["statistics"]["total_entries"] = 1
                    
        else:
            validation_results["issues"].append("Unsupported file format. Use .txt or .json")
            return validation_results
        
        # Check if data is not empty
        if validation_results["statistics"].get("total_lines", 0) == 0 and \
           validation_results["statistics"].get("total_entries", 0) == 0:
            validation_results["issues"].append("Data file is empty")
            return validation_results
        
        validation_results["valid"] = True
        
    except Exception as e:
        validation_results["issues"].append(f"Error reading data file: {str(e)}")
    
    return validation_results


@router.get("/metrics")
async def get_training_metrics() -> Dict[str, Any]:
    """
    Get training metrics from database.
    
    Returns:
        Training metrics
    """
    from database.models import TrainingLog
    from database.connection import get_db
    
    db = next(get_db())
    try:
        # Get latest training logs
        logs = db.query(TrainingLog).order_by(TrainingLog.timestamp.desc()).limit(100).all()
        
        metrics = {
            "total_logs": len(logs),
            "latest_loss": logs[0].loss if logs else None,
            "latest_perplexity": logs[0].perplexity if logs else None,
            "training_progress": []
        }
        
        # Process logs for progress tracking
        for log in logs:
            metrics["training_progress"].append({
                "epoch": log.epoch,
                "step": log.step,
                "loss": log.loss,
                "perplexity": log.perplexity,
                "timestamp": log.timestamp.isoformat()
            })
        
        return metrics
        
    except Exception as e:
        logger.error(f"Failed to get training metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()
