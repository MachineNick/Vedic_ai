"""
Text preprocessing utilities for Vedic texts.
"""

import re
import unicodedata
from typing import List, Dict, Any, Optional
from utils.logger import get_logger

logger = get_logger("preprocessing")


class VedicTextPreprocessor:
    """Preprocessor for Vedic texts with support for Sanskrit, Hindi, and English."""
    
    def __init__(self):
        self.sanskrit_patterns = {
            # Sanskrit diacritics and special characters
            'sanskrit_chars': r'[\u0900-\u097F]',
            # Devanagari script
            'devanagari': r'[\u0900-\u097F]',
            # Common Sanskrit transliteration patterns
            'transliteration': r'[a-zA-Zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]'
        }
        
        self.hindi_patterns = {
            # Hindi/Devanagari characters
            'hindi_chars': r'[\u0900-\u097F]',
            # Common Hindi words
            'hindi_words': r'[\u0900-\u097F]+'
        }
        
        self.cleaning_patterns = [
            # Remove extra whitespace
            (r'\s+', ' '),
            # Remove special characters but keep Sanskrit/Hindi
            (r'[^\w\s\u0900-\u097F]', ' '),
            # Remove multiple spaces
            (r' +', ' '),
            # Remove leading/trailing spaces
            (r'^\s+|\s+$', '')
        ]
    
    def detect_language(self, text: str) -> str:
        """
        Detect the primary language of the text.
        
        Args:
            text: Input text
            
        Returns:
            Detected language ('sanskrit', 'hindi', 'english', 'mixed')
        """
        # Count characters from different scripts
        devanagari_count = len(re.findall(self.sanskrit_patterns['devanagari'], text))
        latin_count = len(re.findall(r'[a-zA-Z]', text))
        total_chars = len(re.sub(r'\s', '', text))
        
        if total_chars == 0:
            return 'unknown'
        
        devanagari_ratio = devanagari_count / total_chars
        latin_ratio = latin_count / total_chars
        
        if devanagari_ratio > 0.7:
            return 'sanskrit' if self._is_sanskrit(text) else 'hindi'
        elif latin_ratio > 0.7:
            return 'english'
        else:
            return 'mixed'
    
    def _is_sanskrit(self, text: str) -> bool:
        """Check if text is Sanskrit based on specific patterns."""
        # Look for Sanskrit-specific characters and patterns
        sanskrit_indicators = [
            r'[ṃḥ]',  # Anusvara and visarga
            r'[āīūṛṝḷḹēō]',  # Long vowels
            r'[ṅñṭḍṇśṣ]',  # Special consonants
            r'[॰॥]'  # Sanskrit punctuation
        ]
        
        for pattern in sanskrit_indicators:
            if re.search(pattern, text):
                return True
        
        return False
    
    def clean_text(self, text: str, preserve_sanskrit: bool = True) -> str:
        """
        Clean and normalize text.
        
        Args:
            text: Input text
            preserve_sanskrit: Whether to preserve Sanskrit characters
            
        Returns:
            Cleaned text
        """
        # Normalize Unicode
        text = unicodedata.normalize('NFC', text)
        
        # Apply cleaning patterns
        for pattern, replacement in self.cleaning_patterns:
            if preserve_sanskrit and 'sanskrit' in pattern:
                continue
            text = re.sub(pattern, replacement, text)
        
        return text.strip()
    
    def tokenize_sanskrit(self, text: str) -> List[str]:
        """
        Tokenize Sanskrit text preserving word boundaries.
        
        Args:
            text: Sanskrit text
            
        Returns:
            List of tokens
        """
        # Sanskrit word boundaries are more complex
        # This is a simplified approach
        tokens = re.findall(r'[\u0900-\u097F]+|[a-zA-Z]+|\d+', text)
        return [token for token in tokens if token.strip()]
    
    def extract_verses(self, text: str) -> List[Dict[str, Any]]:
        """
        Extract verses from Vedic text.
        
        Args:
            text: Vedic text
            
        Returns:
            List of verse dictionaries
        """
        verses = []
        
        # Common verse patterns
        verse_patterns = [
            r'(\d+\.\d+\.\d+)\s*(.+)',  # Rigveda style: 1.1.1
            r'(\d+\.\d+)\s*(.+)',       # Upanishad style: 1.1
            r'(\d+)\s*(.+)',            # Simple numbering: 1
            r'([॰॥])\s*(.+)'            # Sanskrit punctuation
        ]
        
        lines = text.split('\n')
        current_verse = None
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            verse_found = False
            for pattern in verse_patterns:
                match = re.match(pattern, line)
                if match:
                    verse_number = match.group(1)
                    verse_text = match.group(2)
                    
                    if current_verse:
                        verses.append(current_verse)
                    
                    current_verse = {
                        'number': verse_number,
                        'text': verse_text,
                        'language': self.detect_language(verse_text)
                    }
                    verse_found = True
                    break
            
            if not verse_found and current_verse:
                # Continue current verse
                current_verse['text'] += ' ' + line
        
        if current_verse:
            verses.append(current_verse)
        
        return verses
    
    def extract_mantras(self, text: str) -> List[str]:
        """
        Extract mantras from Vedic text.
        
        Args:
            text: Vedic text
            
        Returns:
            List of mantras
        """
        # Common mantra patterns
        mantra_patterns = [
            r'ॐ\s*[^।॥]+[।॥]',  # Om followed by text ending with । or ॥
            r'[॰॥]\s*[^।॥]+[।॥]',  # Text between Sanskrit punctuation
            r'[a-zA-Zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ]+\s*[a-zA-Zāīūṛṝḷḹēōṃḥṅñṭḍṇśṣ\s]*[।॥]'  # Transliterated mantras
        ]
        
        mantras = []
        for pattern in mantra_patterns:
            matches = re.findall(pattern, text)
            mantras.extend(matches)
        
        # Clean and deduplicate
        mantras = [self.clean_text(mantra) for mantra in mantras]
        mantras = list(set(mantras))  # Remove duplicates
        
        return mantras
    
    def extract_keywords(self, text: str, language: str = 'auto') -> List[str]:
        """
        Extract keywords from Vedic text.
        
        Args:
            text: Input text
            language: Language for keyword extraction
            
        Returns:
            List of keywords
        """
        if language == 'auto':
            language = self.detect_language(text)
        
        # Clean text
        cleaned_text = self.clean_text(text)
        
        if language in ['sanskrit', 'hindi']:
            # For Sanskrit/Hindi, extract words
            words = re.findall(r'[\u0900-\u097F]+', cleaned_text)
        else:
            # For English, extract words
            words = re.findall(r'[a-zA-Z]+', cleaned_text.lower())
        
        # Filter out common words
        if language == 'english':
            stop_words = {
                'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
                'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'have',
                'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'
            }
            words = [word for word in words if word not in stop_words]
        
        # Count frequency and return most common
        word_freq = {}
        for word in words:
            if len(word) > 2:  # Filter short words
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency and return top keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, freq in sorted_words[:20]]
    
    def preprocess_for_training(self, text: str) -> str:
        """
        Preprocess text for training.
        
        Args:
            text: Input text
            
        Returns:
            Preprocessed text
        """
        # Detect language
        language = self.detect_language(text)
        
        # Add language markers
        if language == 'sanskrit':
            text = f"<sanskrit> {text}"
        elif language == 'hindi':
            text = f"<hindi> {text}"
        else:
            text = f"<english> {text}"
        
        # Clean text
        text = self.clean_text(text)
        
        # Add context markers for different types of content
        if any(keyword in text.lower() for keyword in ['mantra', 'chant', 'prayer']):
            text = f"<mantra> {text}"
        elif any(keyword in text.lower() for keyword in ['verse', 'shloka', 'stanza']):
            text = f"<verse> {text}"
        elif any(keyword in text.lower() for keyword in ['commentary', 'explanation', 'meaning']):
            text = f"<commentary> {text}"
        
        return text


def batch_preprocess_texts(texts: List[str], preprocessor: VedicTextPreprocessor) -> List[str]:
    """
    Batch preprocess multiple texts.
    
    Args:
        texts: List of texts to preprocess
        preprocessor: VedicTextPreprocessor instance
        
    Returns:
        List of preprocessed texts
    """
    processed_texts = []
    
    for text in texts:
        try:
            processed_text = preprocessor.preprocess_for_training(text)
            processed_texts.append(processed_text)
        except Exception as e:
            logger.warning(f"Failed to preprocess text: {e}")
            # Add original text as fallback
            processed_texts.append(text)
    
    return processed_texts


if __name__ == "__main__":
    # Example usage
    preprocessor = VedicTextPreprocessor()
    
    # Sample Vedic text
    sample_text = """
    ॐ भूर्भुवः स्वः
    तत्सवितुर्वरेण्यं
    भर्गो देवस्य धीमहि
    धियो यो नः प्रचोदयात्
    """
    
    # Detect language
    language = preprocessor.detect_language(sample_text)
    print(f"Detected language: {language}")
    
    # Extract verses
    verses = preprocessor.extract_verses(sample_text)
    print(f"Extracted {len(verses)} verses")
    
    # Extract mantras
    mantras = preprocessor.extract_mantras(sample_text)
    print(f"Extracted {len(mantras)} mantras")
    
    # Preprocess for training
    processed = preprocessor.preprocess_for_training(sample_text)
    print(f"Preprocessed text: {processed}")
