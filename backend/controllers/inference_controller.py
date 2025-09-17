"""
Inference controller for Vedic AI with LangChain integration.
"""

import torch
import time
from typing import Dict, List, Optional, Any, Tuple
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain
from langchain.schema import BaseOutputParser
from transformers import PreTrainedTokenizerFast
from config.settings import get_settings
from models.vedic_gpt import VedicGPT, VedicGPTConfig
from utils.tokenizer import VedicTokenizer
from utils.logger import get_logger, LoggerMixin
from database.models import Query, Response
from database.connection import get_db

logger = get_logger("inference_controller")


class VedicOutputParser(BaseOutputParser):
    """Custom output parser for Vedic AI responses."""
    
    def parse(self, text: str) -> Dict[str, Any]:
        """
        Parse the generated text into structured response.
        
        Args:
            text: Generated text
            
        Returns:
            Parsed response dictionary
        """
        # Extract different components from the response
        response_parts = text.split("\n\n")
        
        parsed_response = {
            "main_response": response_parts[0] if response_parts else text,
            "sources": [],
            "suggested_questions": [],
            "style": "factual"
        }
        
        # Look for source references
        for part in response_parts:
            if "Source:" in part or "Reference:" in part:
                parsed_response["sources"].append(part.strip())
            elif "Suggested questions:" in part or "Related questions:" in part:
                questions = part.replace("Suggested questions:", "").replace("Related questions:", "").strip()
                parsed_response["suggested_questions"] = [q.strip() for q in questions.split("\n") if q.strip()]
        
        return parsed_response


class VedicPromptTemplates:
    """Collection of prompt templates for different types of Vedic queries."""
    
    # General Vedic knowledge template
    GENERAL_TEMPLATE = """
You are a knowledgeable Vedic AI assistant with deep understanding of:
- Vedic scriptures (Rigveda, Upanishads, Bhagavad Gita)
- Ayurveda and holistic health
- Yoga and meditation practices
- Vedic philosophy and spirituality
- Sanskrit language and mantras

Context: {context}
Question: {question}

Please provide a comprehensive, accurate, and respectful response based on Vedic knowledge. Include relevant references and suggest follow-up questions.

Response:
"""

    # Ayurveda-specific template
    AYURVEDA_TEMPLATE = """
You are an Ayurvedic expert AI assistant. Provide guidance on:
- Dosha analysis and constitution
- Dietary recommendations
- Herbal remedies and treatments
- Lifestyle modifications
- Preventive healthcare

Context: {context}
Question: {question}

Please provide Ayurvedic guidance with appropriate disclaimers about consulting healthcare professionals.

Response:
"""

    # Yoga and meditation template
    YOGA_TEMPLATE = """
You are a Yoga and meditation expert AI assistant. Provide guidance on:
- Asana (postures) and their benefits
- Pranayama (breathing techniques)
- Meditation practices
- Spiritual development
- Mind-body connection

Context: {context}
Question: {question}

Please provide practical and safe guidance for yoga and meditation practices.

Response:
"""

    # Sanskrit and mantra template
    SANSKRIT_TEMPLATE = """
You are a Sanskrit scholar AI assistant. Provide information about:
- Sanskrit language and grammar
- Vedic mantras and their meanings
- Pronunciation and chanting
- Sacred texts and their significance
- Traditional interpretations

Context: {context}
Question: {question}

Please provide accurate Sanskrit information with proper transliteration and meanings.

Response:
"""

    # Spiritual guidance template
    SPIRITUAL_TEMPLATE = """
You are a spiritual guide AI assistant with knowledge of:
- Vedic philosophy and dharma
- Karma and reincarnation
- Moksha and liberation
- Devotional practices
- Ethical living

Context: {context}
Question: {question}

Please provide thoughtful spiritual guidance while respecting different paths and beliefs.

Response:
"""


class IntentDetector:
    """Intent detection for Vedic queries."""
    
    def __init__(self):
        self.intent_keywords = {
            "ayurveda": ["ayurveda", "ayurvedic", "dosha", "vata", "pitta", "kapha", "health", "medicine", "herb"],
            "yoga": ["yoga", "asana", "pranayama", "meditation", "mindfulness", "posture", "breathing"],
            "sanskrit": ["sanskrit", "mantra", "chant", "pronunciation", "transliteration", "vedic", "scripture"],
            "spiritual": ["spiritual", "dharma", "karma", "moksha", "liberation", "soul", "consciousness", "divine"],
            "general": ["what", "how", "why", "when", "where", "explain", "tell me", "describe"]
        }
    
    def detect_intent(self, query: str) -> Tuple[str, float]:
        """
        Detect the intent of a Vedic query.
        
        Args:
            query: User query
            
        Returns:
            Tuple of (intent, confidence)
        """
        query_lower = query.lower()
        intent_scores = {}
        
        for intent, keywords in self.intent_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            intent_scores[intent] = score / len(keywords)
        
        # Get the intent with highest score
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = intent_scores[best_intent]
        
        return best_intent, confidence


class InferenceController(LoggerMixin):
    """Controller for Vedic AI inference with LangChain integration."""
    
    def __init__(self):
        self.settings = get_settings()
        self.model = None
        self.tokenizer = None
        self.intent_detector = IntentDetector()
        self.output_parser = VedicOutputParser()
        self.prompt_templates = VedicPromptTemplates()
        
    def load_model(self) -> None:
        """Load the trained model and tokenizer."""
        try:
            # Load tokenizer
            self.tokenizer = VedicTokenizer()
            self.tokenizer.load_tokenizer()
            
            # Load model
            if os.path.exists(self.settings.model.path):
                self.model = VedicGPT.from_pretrained(self.settings.model.path)
                self.model.eval()
                self.logger.info("Model and tokenizer loaded successfully")
            else:
                raise FileNotFoundError("Model not found. Please train the model first.")
                
        except Exception as e:
            self.logger.error(f"Failed to load model: {e}")
            raise
    
    def get_prompt_template(self, intent: str) -> PromptTemplate:
        """
        Get appropriate prompt template based on intent.
        
        Args:
            intent: Detected intent
            
        Returns:
            Prompt template
        """
        template_map = {
            "ayurveda": self.prompt_templates.AYURVEDA_TEMPLATE,
            "yoga": self.prompt_templates.YOGA_TEMPLATE,
            "sanskrit": self.prompt_templates.SANSKRIT_TEMPLATE,
            "spiritual": self.prompt_templates.SPIRITUAL_TEMPLATE,
            "general": self.prompt_templates.GENERAL_TEMPLATE
        }
        
        template = template_map.get(intent, self.prompt_templates.GENERAL_TEMPLATE)
        return PromptTemplate(
            input_variables=["context", "question"],
            template=template
        )
    
    def format_prompt(self, query: str, context: Optional[str] = None, intent: str = "general") -> str:
        """
        Format the prompt using LangChain template.
        
        Args:
            query: User query
            context: Additional context
            intent: Detected intent
            
        Returns:
            Formatted prompt
        """
        template = self.get_prompt_template(intent)
        return template.format(context=context or "", question=query)
    
    def generate_response(
        self,
        query: str,
        context: Optional[str] = None,
        max_length: int = 200,
        temperature: float = 0.7,
        top_p: float = 0.9
    ) -> Dict[str, Any]:
        """
        Generate response for a Vedic query.
        
        Args:
            query: User query
            context: Additional context
            max_length: Maximum response length
            temperature: Sampling temperature
            top_p: Top-p sampling parameter
            
        Returns:
            Generated response dictionary
        """
        start_time = time.time()
        
        try:
            # Detect intent
            intent, confidence = self.intent_detector.detect_intent(query)
            
            # Format prompt
            formatted_prompt = self.format_prompt(query, context, intent)
            
            # Tokenize input
            inputs = self.tokenizer.tokenize_text(formatted_prompt)
            input_ids = inputs["input_ids"]
            
            # Generate response
            with torch.no_grad():
                generated_ids = self.model.generate(
                    input_ids=input_ids,
                    max_length=input_ids.size(1) + max_length,
                    temperature=temperature,
                    top_p=top_p,
                    do_sample=True,
                    pad_token_id=self.tokenizer.tokenizer.pad_token_id,
                    eos_token_id=self.tokenizer.tokenizer.eos_token_id
                )
            
            # Decode response
            full_response = self.tokenizer.decode_tokens(generated_ids[0])
            
            # Extract only the generated part
            prompt_length = len(formatted_prompt)
            generated_text = full_response[prompt_length:].strip()
            
            # Parse response
            parsed_response = self.output_parser.parse(generated_text)
            
            processing_time = time.time() - start_time
            
            # Determine response style based on intent
            style_map = {
                "ayurveda": "clinical",
                "yoga": "instructional",
                "sanskrit": "scholarly",
                "spiritual": "devotional",
                "general": "factual"
            }
            
            response_style = style_map.get(intent, "factual")
            
            return {
                "generated_text": parsed_response["main_response"],
                "intent": intent,
                "confidence": confidence,
                "style": response_style,
                "sources": parsed_response["sources"],
                "suggested_questions": parsed_response["suggested_questions"],
                "processing_time": processing_time,
                "model_version": self.settings.model.name
            }
            
        except Exception as e:
            self.logger.error(f"Response generation failed: {e}")
            return {
                "generated_text": "I apologize, but I encountered an error while processing your query. Please try again.",
                "intent": "error",
                "confidence": 0.0,
                "style": "neutral",
                "sources": [],
                "suggested_questions": [],
                "processing_time": time.time() - start_time,
                "error": str(e)
            }
    
    def save_query_and_response(
        self,
        user_id: Optional[int],
        query_text: str,
        response_data: Dict[str, Any]
    ) -> Tuple[int, int]:
        """
        Save query and response to database.
        
        Args:
            user_id: User ID (optional)
            query_text: User query
            response_data: Generated response data
            
        Returns:
            Tuple of (query_id, response_id)
        """
        db = next(get_db())
        try:
            # Save query
            query = Query(
                user_id=user_id,
                query_text=query_text,
                intent=response_data.get("intent"),
                context=response_data.get("context")
            )
            db.add(query)
            db.flush()  # Get the query ID
            
            # Save response
            response = Response(
                query_id=query.id,
                generated_text=response_data["generated_text"],
                confidence_score=response_data.get("confidence"),
                response_style=response_data.get("style"),
                sources=json.dumps(response_data.get("sources", [])),
                processing_time=response_data.get("processing_time"),
                model_version=response_data.get("model_version")
            )
            db.add(response)
            db.commit()
            
            self.logger.info(f"Saved query {query.id} and response {response.id}")
            return query.id, response.id
            
        except Exception as e:
            self.logger.error(f"Failed to save query and response: {e}")
            db.rollback()
            raise
        finally:
            db.close()
    
    def get_conversation_history(
        self,
        user_id: Optional[int] = None,
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Get conversation history for a user.
        
        Args:
            user_id: User ID
            limit: Maximum number of conversations to return
            
        Returns:
            List of conversation dictionaries
        """
        db = next(get_db())
        try:
            query = db.query(Query).join(Response)
            
            if user_id:
                query = query.filter(Query.user_id == user_id)
            
            conversations = query.order_by(Query.timestamp.desc()).limit(limit).all()
            
            history = []
            for conv in conversations:
                history.append({
                    "query_id": conv.id,
                    "query_text": conv.query_text,
                    "intent": conv.intent,
                    "timestamp": conv.timestamp.isoformat(),
                    "responses": [
                        {
                            "response_id": resp.id,
                            "generated_text": resp.generated_text,
                            "confidence_score": resp.confidence_score,
                            "response_style": resp.response_style,
                            "processing_time": resp.processing_time
                        }
                        for resp in conv.responses
                    ]
                })
            
            return history
            
        except Exception as e:
            self.logger.error(f"Failed to get conversation history: {e}")
            return []
        finally:
            db.close()
    
    def process_query(
        self,
        query_text: str,
        user_id: Optional[int] = None,
        context: Optional[str] = None,
        **generation_kwargs
    ) -> Dict[str, Any]:
        """
        Complete query processing pipeline.
        
        Args:
            query_text: User query
            user_id: User ID (optional)
            context: Additional context
            **generation_kwargs: Additional generation parameters
            
        Returns:
            Complete response dictionary
        """
        try:
            # Generate response
            response_data = self.generate_response(
                query_text,
                context=context,
                **generation_kwargs
            )
            
            # Save to database
            query_id, response_id = self.save_query_and_response(
                user_id, query_text, response_data
            )
            
            # Add IDs to response
            response_data["query_id"] = query_id
            response_data["response_id"] = response_id
            
            return response_data
            
        except Exception as e:
            self.logger.error(f"Query processing failed: {e}")
            return {
                "generated_text": "I apologize, but I encountered an error while processing your query.",
                "intent": "error",
                "confidence": 0.0,
                "style": "neutral",
                "sources": [],
                "suggested_questions": [],
                "processing_time": 0.0,
                "error": str(e)
            }
