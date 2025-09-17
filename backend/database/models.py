"""
SQLAlchemy models for Vedic AI database.
"""

from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from .connection import Base


class User(Base):
    """User model for storing user information."""
    
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    queries = relationship("Query", back_populates="user")
    feedback = relationship("Feedback", back_populates="user")


class Query(Base):
    """Query model for storing user queries."""
    
    __tablename__ = "queries"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    query_text = Column(Text, nullable=False)
    intent = Column(String(100), nullable=True)  # Detected intent
    context = Column(Text, nullable=True)  # Extracted context
    language = Column(String(10), default="en")  # Query language
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="queries")
    responses = relationship("Response", back_populates="query")


class Response(Base):
    """Response model for storing AI-generated responses."""
    
    __tablename__ = "responses"
    
    id = Column(Integer, primary_key=True, index=True)
    query_id = Column(Integer, ForeignKey("queries.id"), nullable=False)
    generated_text = Column(Text, nullable=False)
    confidence_score = Column(Float, nullable=True)  # Model confidence
    response_style = Column(String(50), nullable=True)  # e.g., "factual", "devotional"
    sources = Column(Text, nullable=True)  # JSON string of source references
    processing_time = Column(Float, nullable=True)  # Time taken to generate
    model_version = Column(String(50), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    query = relationship("Query", back_populates="responses")
    feedback = relationship("Feedback", back_populates="response")


class Feedback(Base):
    """Feedback model for storing user feedback on responses."""
    
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    response_id = Column(Integer, ForeignKey("responses.id"), nullable=False)
    rating = Column(Integer, nullable=True)  # 1-5 scale
    is_helpful = Column(Boolean, nullable=True)
    feedback_text = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="feedback")
    response = relationship("Response", back_populates="feedback")


class TrainingLog(Base):
    """Training log model for storing training metrics and checkpoints."""
    
    __tablename__ = "training_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    model_name = Column(String(100), nullable=False)
    epoch = Column(Integer, nullable=False)
    step = Column(Integer, nullable=False)
    loss = Column(Float, nullable=False)
    perplexity = Column(Float, nullable=True)
    learning_rate = Column(Float, nullable=True)
    gradient_norm = Column(Float, nullable=True)
    checkpoint_path = Column(String(500), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)


class VedicText(Base):
    """Model for storing processed Vedic texts and scriptures."""
    
    __tablename__ = "vedic_texts"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    author = Column(String(100), nullable=True)
    text_type = Column(String(50), nullable=False)  # e.g., "rigveda", "upanishad", "gita"
    chapter = Column(String(50), nullable=True)
    verse_number = Column(String(20), nullable=True)
    original_text = Column(Text, nullable=False)
    translation = Column(Text, nullable=True)
    commentary = Column(Text, nullable=True)
    language = Column(String(10), default="sanskrit")
    created_at = Column(DateTime, default=datetime.utcnow)
