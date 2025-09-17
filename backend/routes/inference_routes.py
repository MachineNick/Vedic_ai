"""
FastAPI routes for Vedic AI inference.
"""

from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from controllers.inference_controller import InferenceController
from database.models import Feedback
from database.connection import get_db
from sqlalchemy.orm import Session
from utils.logger import get_logger

logger = get_logger("inference_routes")
router = APIRouter(prefix="/api", tags=["inference"])

# Global inference controller instance
inference_controller = None


def get_inference_controller() -> InferenceController:
    """Get inference controller instance."""
    global inference_controller
    if inference_controller is None:
        inference_controller = InferenceController()
        inference_controller.load_model()
    return inference_controller


# Pydantic models for request/response
class QueryRequest(BaseModel):
    """Request model for Vedic AI queries."""
    query: str = Field(..., description="User query about Vedic knowledge")
    user_id: Optional[int] = Field(None, description="User ID (optional)")
    context: Optional[str] = Field(None, description="Additional context")
    max_length: int = Field(200, description="Maximum response length")
    temperature: float = Field(0.7, description="Sampling temperature")
    top_p: float = Field(0.9, description="Top-p sampling parameter")


class QueryResponse(BaseModel):
    """Response model for Vedic AI queries."""
    generated_text: str = Field(..., description="Generated response")
    intent: str = Field(..., description="Detected intent")
    confidence: float = Field(..., description="Confidence score")
    style: str = Field(..., description="Response style")
    sources: List[str] = Field(..., description="Source references")
    suggested_questions: List[str] = Field(..., description="Suggested follow-up questions")
    processing_time: float = Field(..., description="Processing time in seconds")
    model_version: str = Field(..., description="Model version")
    query_id: int = Field(..., description="Query ID")
    response_id: int = Field(..., description="Response ID")


class FeedbackRequest(BaseModel):
    """Request model for feedback."""
    response_id: int = Field(..., description="Response ID to provide feedback for")
    user_id: Optional[int] = Field(None, description="User ID (optional)")
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1-5")
    is_helpful: Optional[bool] = Field(None, description="Whether the response was helpful")
    feedback_text: Optional[str] = Field(None, description="Additional feedback text")


class ConversationHistory(BaseModel):
    """Model for conversation history."""
    query_id: int = Field(..., description="Query ID")
    query_text: str = Field(..., description="Query text")
    intent: Optional[str] = Field(None, description="Detected intent")
    timestamp: str = Field(..., description="Timestamp")
    responses: List[Dict[str, Any]] = Field(..., description="Response data")


@router.post("/predict", response_model=QueryResponse)
async def predict(
    request: QueryRequest,
    background_tasks: BackgroundTasks,
    controller: InferenceController = Depends(get_inference_controller)
) -> QueryResponse:
    """
    Generate a response for a Vedic AI query.
    
    Args:
        request: Query request
        background_tasks: Background tasks
        controller: Inference controller
        
    Returns:
        Generated response
    """
    try:
        logger.info(f"Processing query: {request.query[:100]}...")
        
        # Process the query
        response_data = controller.process_query(
            query_text=request.query,
            user_id=request.user_id,
            context=request.context,
            max_length=request.max_length,
            temperature=request.temperature,
            top_p=request.top_p
        )
        
        # Check for errors
        if "error" in response_data:
            raise HTTPException(status_code=500, detail=response_data["error"])
        
        logger.info(f"Query processed successfully. Response ID: {response_data['response_id']}")
        
        return QueryResponse(**response_data)
        
    except Exception as e:
        logger.error(f"Prediction failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history", response_model=List[ConversationHistory])
async def get_history(
    user_id: Optional[int] = None,
    limit: int = 10,
    controller: InferenceController = Depends(get_inference_controller)
) -> List[ConversationHistory]:
    """
    Get conversation history for a user.
    
    Args:
        user_id: User ID (optional)
        limit: Maximum number of conversations to return
        controller: Inference controller
        
    Returns:
        List of conversation history
    """
    try:
        history = controller.get_conversation_history(user_id=user_id, limit=limit)
        
        return [ConversationHistory(**conv) for conv in history]
        
    except Exception as e:
        logger.error(f"Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/feedback")
async def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_db)
) -> Dict[str, str]:
    """
    Submit feedback for a response.
    
    Args:
        request: Feedback request
        db: Database session
        
    Returns:
        Success message
    """
    try:
        # Create feedback record
        feedback = Feedback(
            user_id=request.user_id,
            response_id=request.response_id,
            rating=request.rating,
            is_helpful=request.is_helpful,
            feedback_text=request.feedback_text
        )
        
        db.add(feedback)
        db.commit()
        
        logger.info(f"Feedback submitted for response {request.response_id}")
        
        return {"message": "Feedback submitted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to submit feedback: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/topics")
async def get_topics() -> Dict[str, List[Dict[str, str]]]:
    """
    Get available Vedic topics and categories.
    
    Returns:
        Dictionary of topics and categories
    """
    topics = {
        "topics": [
            {"name": "Ayurveda", "description": "Ancient Indian system of medicine and wellness"},
            {"name": "Yoga", "description": "Physical and spiritual practices"},
            {"name": "Meditation", "description": "Mindfulness and awareness techniques"},
            {"name": "Vedic Philosophy", "description": "Ancient wisdom and teachings"},
            {"name": "Sanskrit", "description": "Sacred language and mantras"},
            {"name": "Scriptures", "description": "Vedic texts and commentaries"},
            {"name": "Rituals", "description": "Sacred ceremonies and practices"},
            {"name": "Astrology", "description": "Vedic astrology and planetary influences"}
        ],
        "categories": [
            {
                "name": "Health & Wellness",
                "topics": ["Ayurveda", "Yoga", "Meditation"]
            },
            {
                "name": "Spirituality",
                "topics": ["Vedic Philosophy", "Scriptures", "Rituals"]
            },
            {
                "name": "Language & Culture",
                "topics": ["Sanskrit", "Scriptures"]
            },
            {
                "name": "Cosmic Sciences",
                "topics": ["Astrology", "Vedic Philosophy"]
            }
        ]
    }
    
    return topics


@router.get("/search")
async def search_topics(
    query: str,
    category: Optional[str] = None,
    limit: int = 10
) -> Dict[str, Any]:
    """
    Search for topics and information.
    
    Args:
        query: Search query
        category: Category filter (optional)
        limit: Maximum number of results
        
    Returns:
        Search results
    """
    # This is a placeholder for future RAG implementation
    # For now, return mock search results
    mock_results = {
        "query": query,
        "results": [
            {
                "title": f"Search result for '{query}'",
                "content": f"This is a mock search result for the query: {query}",
                "relevance": 0.8,
                "category": category or "general"
            }
        ],
        "total_results": 1,
        "category_filter": category
    }
    
    return mock_results


@router.get("/intent/{query}")
async def detect_intent(
    query: str,
    controller: InferenceController = Depends(get_inference_controller)
) -> Dict[str, Any]:
    """
    Detect the intent of a query.
    
    Args:
        query: Query to analyze
        controller: Inference controller
        
    Returns:
        Intent detection results
    """
    try:
        intent, confidence = controller.intent_detector.detect_intent(query)
        
        return {
            "query": query,
            "intent": intent,
            "confidence": confidence,
            "suggested_template": controller.get_prompt_template(intent).template[:100] + "..."
        }
        
    except Exception as e:
        logger.error(f"Intent detection failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
