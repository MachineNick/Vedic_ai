"""
Script to create a mock database with sample data for testing.
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from database.connection import create_tables, engine
from database.models import User, Query, Response, Feedback, TrainingLog, VedicText
from config.settings import get_settings
from utils.logger import setup_logger, get_logger

# Setup logging
setup_logger()
logger = get_logger("create_mock_database")


def create_mock_users():
    """Create mock users for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        mock_users = [
            User(
                username="vedic_enthusiast",
                email="user1@vedicai.com",
                created_at=datetime.utcnow() - timedelta(days=30)
            ),
            User(
                username="yoga_practitioner",
                email="user2@vedicai.com",
                created_at=datetime.utcnow() - timedelta(days=15)
            ),
            User(
                username="ayurveda_student",
                email="user3@vedicai.com",
                created_at=datetime.utcnow() - timedelta(days=7)
            ),
            User(
                username="sanskrit_scholar",
                email="user4@vedicai.com",
                created_at=datetime.utcnow() - timedelta(days=3)
            ),
            User(
                username="spiritual_seeker",
                email="user5@vedicai.com",
                created_at=datetime.utcnow() - timedelta(days=1)
            )
        ]
        
        for user in mock_users:
            db.add(user)
        
        db.commit()
        logger.info(f"Created {len(mock_users)} mock users")
        return [user.id for user in mock_users]
        
    except Exception as e:
        logger.error(f"Failed to create mock users: {e}")
        db.rollback()
        return []
    finally:
        db.close()


def create_mock_vedic_texts():
    """Create mock Vedic texts for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        mock_texts = [
            # Rigveda
            VedicText(
                title="Rigveda 1.1.1 - Agni Sukta",
                text_type="rigveda",
                chapter="1",
                verse_number="1.1",
                original_text="अग्निमीळे पुरोहितं यज्ञस्य देवं रत्वीजम | होतारं रत्नधातमम ||",
                translation="I praise Agni, the priest, the divine minister of sacrifice, the invoker, the best bestower of wealth.",
                commentary="This is the first verse of the Rigveda, invoking Agni, the fire god, as the divine priest who carries our offerings to the gods.",
                language="sanskrit"
            ),
            VedicText(
                title="Rigveda 1.1.2",
                text_type="rigveda",
                chapter="1",
                verse_number="1.2",
                original_text="अग्निः पूर्वेभिरृषिभिरीड्यो नूतनैरुत | स देवाँ एह वक्षति ||",
                translation="Agni, worthy of praise by ancient sages and modern ones, will bring the gods here.",
                commentary="This verse emphasizes Agni's role as the messenger between humans and gods, praised by sages of all ages.",
                language="sanskrit"
            ),
            
            # Bhagavad Gita
            VedicText(
                title="Bhagavad Gita 2.47 - Karma Yoga",
                text_type="gita",
                chapter="2",
                verse_number="47",
                original_text="कर्मण्येवाधिकारस्ते मा फलेषु कदाचन | मा कर्मफलहेतुर्भूर्मा ते सङ्गोऽस्त्वकर्मणि ||",
                translation="You have a right to perform your prescribed duty, but not to the fruits of action. Never consider yourself the cause of the results of your activities, and never be attached to not doing your duty.",
                commentary="This is one of the most famous verses of the Gita, teaching the principle of Karma Yoga - performing duty without attachment to results.",
                language="sanskrit"
            ),
            VedicText(
                title="Bhagavad Gita 4.7 - Avatar Concept",
                text_type="gita",
                chapter="4",
                verse_number="7",
                original_text="यदा यदा हि धर्मस्य ग्लानिर्भवति भारत | अभ्युत्थानमधर्मस्य तदात्मानं सृजाम्यहम् ||",
                translation="Whenever and wherever there is a decline in religious practice and a predominant rise of irreligion, at that time I descend Myself.",
                commentary="This verse explains the concept of divine incarnation (avatar) - God descends to earth to restore dharma when it declines.",
                language="sanskrit"
            ),
            
            # Upanishads
            VedicText(
                title="Katha Upanishad 1.2.20",
                text_type="upanishad",
                chapter="1",
                verse_number="2.20",
                original_text="अणोरणीयान् महतो महीयान् आत्मास्य जन्तोर्निहितो गुहायाम् |",
                translation="The Self is smaller than the smallest, greater than the greatest. It is hidden in the heart of every creature.",
                commentary="This verse describes the paradoxical nature of the Self (Atman) - it is both infinitesimally small and infinitely large.",
                language="sanskrit"
            ),
            
            # Ayurveda
            VedicText(
                title="Ayurvedic Principle - Tridosha",
                text_type="ayurveda",
                original_text="वातः पित्तं कफश्चेति त्रयो दोषाः समासतः |",
                translation="Vata, Pitta, and Kapha are the three doshas in brief.",
                commentary="The fundamental principle of Ayurveda is the balance of three doshas (biological energies) that govern all physiological and psychological functions.",
                language="sanskrit"
            ),
            VedicText(
                title="Ayurvedic Health Principle",
                text_type="ayurveda",
                original_text="सर्वे भवन्तु सुखिनः सर्वे सन्तु निरामयाः | सर्वे भद्राणि पश्यन्तु मा कश्चिद्दुःखभाग्भवेत् ||",
                translation="May all be happy, may all be free from illness, may all see what is auspicious, may no one suffer.",
                commentary="This is a universal prayer for the well-being of all beings, reflecting the compassionate nature of Ayurvedic philosophy.",
                language="sanskrit"
            ),
            
            # Yoga
            VedicText(
                title="Yoga Sutra 1.2 - Definition of Yoga",
                text_type="yoga",
                chapter="1",
                verse_number="2",
                original_text="योगश्चित्तवृत्तिनिरोधः ||",
                translation="Yoga is the cessation of fluctuations in consciousness.",
                commentary="Patanjali's definition of yoga as the stilling of the mind's fluctuations, leading to self-realization.",
                language="sanskrit"
            ),
            VedicText(
                title="Yoga Sutra 2.46 - Asana Definition",
                text_type="yoga",
                chapter="2",
                verse_number="46",
                original_text="स्थिरसुखमासनम् ||",
                translation="Asana is a steady and comfortable posture.",
                commentary="The definition of asana (yoga posture) as a position that is both stable and comfortable.",
                language="sanskrit"
            ),
            
            # Sanskrit Grammar
            VedicText(
                title="Sanskrit Grammar - Sandhi Rules",
                text_type="sanskrit",
                original_text="सन्धिः स्वरसन्धिः व्यञ्जनसन्धिः विसर्गसन्धिः च |",
                translation="Sandhi is of three types: vowel sandhi, consonant sandhi, and visarga sandhi.",
                commentary="Sandhi refers to the phonetic changes that occur when words are combined in Sanskrit.",
                language="sanskrit"
            )
        ]
        
        for text in mock_texts:
            db.add(text)
        
        db.commit()
        logger.info(f"Created {len(mock_texts)} mock Vedic texts")
        return [text.id for text in mock_texts]
        
    except Exception as e:
        logger.error(f"Failed to create mock Vedic texts: {e}")
        db.rollback()
        return []
    finally:
        db.close()


def create_mock_queries_and_responses(user_ids):
    """Create mock queries and responses for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        mock_data = [
            {
                "query": "What is Ayurveda?",
                "intent": "ayurveda",
                "response": "Ayurveda is an ancient Indian system of medicine and wellness that focuses on balancing the body, mind, and spirit. It emphasizes natural healing, dietary practices, herbal remedies, and lifestyle modifications to maintain health and prevent disease.",
                "confidence": 0.95,
                "style": "clinical"
            },
            {
                "query": "Tell me about the three doshas",
                "intent": "ayurveda",
                "response": "The three doshas are Vata (air and space), Pitta (fire and water), and Kapha (earth and water). These biological energies govern all physiological and psychological functions in the body. Balance of these doshas is essential for health.",
                "confidence": 0.92,
                "style": "clinical"
            },
            {
                "query": "What is the meaning of the Gayatri Mantra?",
                "intent": "sanskrit",
                "response": "The Gayatri Mantra is a sacred Vedic chant that means: 'We meditate on the glory of the Creator who has created the universe, who is worthy of worship, who is the embodiment of knowledge and light, who is the remover of all sin and ignorance. May He enlighten our intellect.'",
                "confidence": 0.88,
                "style": "devotional"
            },
            {
                "query": "How do I start practicing yoga?",
                "intent": "yoga",
                "response": "To start practicing yoga, begin with basic asanas (postures) like Tadasana (Mountain Pose), Adho Mukha Svanasana (Downward Dog), and simple breathing exercises. Start with 15-20 minutes daily, focus on proper alignment, and gradually increase duration. Consider learning from a qualified teacher.",
                "confidence": 0.90,
                "style": "instructional"
            },
            {
                "query": "What is the significance of Om?",
                "intent": "spiritual",
                "response": "Om (AUM) is the primordial sound of the universe, representing the three states of consciousness (waking, dreaming, deep sleep) and the fourth state (turiya). It is considered the most sacred mantra in Hinduism and is used in meditation and spiritual practices.",
                "confidence": 0.93,
                "style": "devotional"
            },
            {
                "query": "Explain the concept of dharma",
                "intent": "spiritual",
                "response": "Dharma refers to the righteous way of living, moral duty, and the cosmic order. It encompasses one's duties, responsibilities, and the path of righteousness. Following dharma leads to harmony in society and spiritual growth.",
                "confidence": 0.87,
                "style": "philosophical"
            },
            {
                "query": "What are the benefits of meditation?",
                "intent": "yoga",
                "response": "Meditation offers numerous benefits including reduced stress and anxiety, improved focus and concentration, better emotional regulation, enhanced self-awareness, improved sleep quality, and overall mental and physical well-being.",
                "confidence": 0.91,
                "style": "instructional"
            },
            {
                "query": "Tell me about the Vedas",
                "intent": "general",
                "response": "The Vedas are the oldest sacred texts of Hinduism, consisting of four collections: Rigveda (hymns), Samaveda (chants), Yajurveda (rituals), and Atharvaveda (spells and charms). They contain spiritual knowledge, philosophical insights, and guidance for righteous living.",
                "confidence": 0.94,
                "style": "factual"
            },
            {
                "query": "What is the meaning of Namaste?",
                "intent": "sanskrit",
                "response": "Namaste means 'I bow to you' or 'The divine in me honors the divine in you.' It is a respectful greeting that acknowledges the spiritual essence in each person. The gesture involves bringing palms together at the heart center.",
                "confidence": 0.89,
                "style": "factual"
            },
            {
                "query": "How can I improve my Sanskrit pronunciation?",
                "intent": "sanskrit",
                "response": "To improve Sanskrit pronunciation: 1) Learn the correct pronunciation of each letter, 2) Practice with audio recordings, 3) Understand the difference between short and long vowels, 4) Learn the proper pronunciation of conjunct consonants, 5) Practice with a knowledgeable teacher.",
                "confidence": 0.86,
                "style": "instructional"
            }
        ]
        
        queries_created = []
        responses_created = []
        
        for i, data in enumerate(mock_data):
            # Create query
            query = Query(
                user_id=random.choice(user_ids) if user_ids else None,
                query_text=data["query"],
                intent=data["intent"],
                language="english",
                timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 72))
            )
            db.add(query)
            db.flush()  # Get the query ID
            
            # Create response
            response = Response(
                query_id=query.id,
                generated_text=data["response"],
                confidence_score=data["confidence"],
                response_style=data["style"],
                sources=["Vedic Knowledge Base", "Traditional Scriptures"],
                processing_time=random.uniform(0.5, 2.0),
                model_version="vedic-gpt-v1.0",
                timestamp=query.timestamp + timedelta(seconds=random.randint(1, 10))
            )
            db.add(response)
            db.flush()  # Get the response ID
            
            queries_created.append(query.id)
            responses_created.append(response.id)
        
        db.commit()
        logger.info(f"Created {len(queries_created)} mock queries and {len(responses_created)} responses")
        return queries_created, responses_created
        
    except Exception as e:
        logger.error(f"Failed to create mock queries and responses: {e}")
        db.rollback()
        return [], []
    finally:
        db.close()


def create_mock_feedback(response_ids, user_ids):
    """Create mock feedback for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        feedback_data = [
            {"rating": 5, "is_helpful": True, "text": "Very informative and accurate!"},
            {"rating": 4, "is_helpful": True, "text": "Good explanation, helped me understand better."},
            {"rating": 5, "is_helpful": True, "text": "Excellent response, exactly what I was looking for."},
            {"rating": 3, "is_helpful": True, "text": "Helpful but could be more detailed."},
            {"rating": 4, "is_helpful": True, "text": "Clear and well-structured answer."},
            {"rating": 5, "is_helpful": True, "text": "Perfect! This is exactly what I needed."},
            {"rating": 2, "is_helpful": False, "text": "Not very clear, needs more explanation."},
            {"rating": 4, "is_helpful": True, "text": "Good information, thank you!"},
            {"rating": 5, "is_helpful": True, "text": "Amazing response, very helpful for my studies."},
            {"rating": 3, "is_helpful": True, "text": "Decent answer, but could be improved."}
        ]
        
        feedback_created = []
        
        for i, response_id in enumerate(response_ids):
            if i < len(feedback_data):
                feedback = Feedback(
                    user_id=random.choice(user_ids) if user_ids else None,
                    response_id=response_id,
                    rating=feedback_data[i]["rating"],
                    is_helpful=feedback_data[i]["is_helpful"],
                    feedback_text=feedback_data[i]["text"],
                    timestamp=datetime.utcnow() - timedelta(hours=random.randint(1, 48))
                )
                db.add(feedback)
                feedback_created.append(feedback.id)
        
        db.commit()
        logger.info(f"Created {len(feedback_created)} mock feedback entries")
        return feedback_created
        
    except Exception as e:
        logger.error(f"Failed to create mock feedback: {e}")
        db.rollback()
        return []
    finally:
        db.close()


def create_mock_training_logs():
    """Create mock training logs for testing."""
    from sqlalchemy.orm import sessionmaker
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        training_logs = []
        
        # Create training logs for 3 epochs
        for epoch in range(1, 4):
            for step in range(0, 1000, 50):  # Every 50 steps
                loss = 2.5 - (epoch * 0.3) - (step * 0.001) + random.uniform(-0.1, 0.1)
                perplexity = random.uniform(8.0, 15.0) - (epoch * 1.5)
                
                log = TrainingLog(
                    model_name="vedic-gpt",
                    epoch=epoch,
                    step=step,
                    loss=max(0.1, loss),  # Ensure positive loss
                    perplexity=max(1.0, perplexity),  # Ensure positive perplexity
                    learning_rate=5e-5 * (0.9 ** (step // 100)),
                    gradient_norm=random.uniform(0.5, 2.0),
                    checkpoint_path=f"./models/vedic-gpt/checkpoints/epoch-{epoch}-step-{step}",
                    timestamp=datetime.utcnow() - timedelta(days=30-epoch*10, hours=step//50)
                )
                db.add(log)
                training_logs.append(log.id)
        
        db.commit()
        logger.info(f"Created {len(training_logs)} mock training logs")
        return training_logs
        
    except Exception as e:
        logger.error(f"Failed to create mock training logs: {e}")
        db.rollback()
        return []
    finally:
        db.close()


def main():
    """Main function to create mock database."""
    logger.info("Creating mock database with sample data...")
    
    try:
        # Create tables
        create_tables()
        logger.info("Database tables created/verified")
        
        # Create mock data
        user_ids = create_mock_users()
        text_ids = create_mock_vedic_texts()
        query_ids, response_ids = create_mock_queries_and_responses(user_ids)
        feedback_ids = create_mock_feedback(response_ids, user_ids)
        training_log_ids = create_mock_training_logs()
        
        logger.info("Mock database creation completed successfully!")
        logger.info(f"Summary:")
        logger.info(f"  - Users: {len(user_ids)}")
        logger.info(f"  - Vedic Texts: {len(text_ids)}")
        logger.info(f"  - Queries: {len(query_ids)}")
        logger.info(f"  - Responses: {len(response_ids)}")
        logger.info(f"  - Feedback: {len(feedback_ids)}")
        logger.info(f"  - Training Logs: {len(training_log_ids)}")
        
    except Exception as e:
        logger.error(f"Mock database creation failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
