"""
Database setup script for Vedic AI backend.
"""

import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from database.connection import create_tables, engine
from database.models import User, Query, Response, Feedback, TrainingLog, VedicText
from config.settings import get_settings
from utils.logger import setup_logger, get_logger

# Setup logging
setup_logger()
logger = get_logger("setup_database")


def create_sample_data():
    """Create sample data for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Create sample user
        sample_user = User(
            username="vedic_enthusiast",
            email="user@vedicai.com"
        )
        db.add(sample_user)
        db.flush()
        
        # Create sample Vedic texts
        sample_texts = [
            VedicText(
                title="Rigveda 1.1.1",
                text_type="rigveda",
                chapter="1",
                verse_number="1.1",
                original_text="अग्निमीळे पुरोहितं यज्ञस्य देवं रत्वीजम | होतारं रत्नधातमम ||",
                translation="I praise Agni, the priest, the divine minister of sacrifice, the invoker, the best bestower of wealth.",
                language="sanskrit"
            ),
            VedicText(
                title="Bhagavad Gita 2.47",
                text_type="gita",
                chapter="2",
                verse_number="47",
                original_text="कर्मण्येवाधिकारस्ते मा फलेषु कदाचन | मा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि ||",
                translation="You have a right to perform your prescribed duty, but not to the fruits of action. Never consider yourself the cause of the results of your activities, and never be attached to not doing your duty.",
                language="sanskrit"
            ),
            VedicText(
                title="Ayurvedic Principle",
                text_type="ayurveda",
                original_text="सर्वे भवन्तु सुखिनः सर्वे सन्तु निरामयाः | सर्वे भद्राणि पश्यन्तु मा कश्चिद्दुःखभाग्भवेत् ||",
                translation="May all be happy, may all be free from illness, may all see what is auspicious, may no one suffer.",
                language="sanskrit"
            )
        ]
        
        for text in sample_texts:
            db.add(text)
        
        db.commit()
        logger.info("Sample data created successfully")
        
    except Exception as e:
        logger.error(f"Failed to create sample data: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def main():
    """Main setup function."""
    settings = get_settings()
    
    logger.info("Setting up Vedic AI database...")
    
    try:
        # Create tables
        create_tables()
        logger.info("Database tables created successfully")
        
        # Create sample data
        create_sample_data()
        logger.info("Sample data created successfully")
        
        logger.info("Database setup completed successfully!")
        
    except Exception as e:
        logger.error(f"Database setup failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
