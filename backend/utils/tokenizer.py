"""
Tokenizer training and management utilities for Vedic AI.
"""

import os
import json
from pathlib import Path
from typing import List, Dict, Optional, Union
from tokenizers import Tokenizer, models, pre_tokenizers, trainers, processors
from tokenizers.normalizers import NFD, Lowercase, StripAccents
from transformers import PreTrainedTokenizerFast
from config.settings import get_settings
from utils.logger import get_logger

logger = get_logger("tokenizer")


class VedicTokenizer:
    """
    Custom tokenizer for Vedic texts supporting Sanskrit, Hindi, and English.
    """
    
    def __init__(self, tokenizer_path: Optional[str] = None):
        """
        Initialize Vedic tokenizer.
        
        Args:
            tokenizer_path: Path to existing tokenizer files
        """
        self.settings = get_settings()
        self.tokenizer_path = tokenizer_path or self.settings.model.tokenizer_path
        self.tokenizer = None
        self.vocab_size = self.settings.model.vocab_size
        
    def train_tokenizer(
        self,
        text_files: List[str],
        vocab_size: Optional[int] = None,
        min_frequency: int = 2,
        special_tokens: Optional[List[str]] = None
    ) -> None:
        """
        Train a new tokenizer on Vedic texts.
        
        Args:
            text_files: List of text file paths to train on
            vocab_size: Vocabulary size
            min_frequency: Minimum frequency for tokens
            special_tokens: List of special tokens to add
        """
        if vocab_size is None:
            vocab_size = self.vocab_size
            
        if special_tokens is None:
            special_tokens = [
                "<pad>", "<unk>", "<s>", "</s>", "<sep>",
                "<vedic>", "<sanskrit>", "<hindi>", "<english>",
                "<question>", "<answer>", "<context>"
            ]
        
        logger.info(f"Training tokenizer with vocab_size={vocab_size}")
        
        # Initialize tokenizer
        tokenizer = Tokenizer(models.BPE(unk_token="<unk>"))
        
        # Add normalizers for multilingual support
        tokenizer.normalizer = NFD() | Lowercase() | StripAccents()
        
        # Add pre-tokenizer
        tokenizer.pre_tokenizer = pre_tokenizers.WhitespaceSplit()
        
        # Add post-processor
        tokenizer.post_processor = processors.TemplateProcessing(
            single="<s> $A </s>",
            pair="<s> $A <sep> $B:1 </s>",
            special_tokens=[
                ("<s>", 2),
                ("</s>", 3),
                ("<sep>", 4),
            ]
        )
        
        # Train tokenizer
        trainer = trainers.BpeTrainer(
            vocab_size=vocab_size,
            min_frequency=min_frequency,
            special_tokens=special_tokens,
            show_progress=True
        )
        
        # Read and process text files
        all_texts = []
        for file_path in text_files:
            logger.info(f"Processing file: {file_path}")
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
                all_texts.append(text)
        
        # Train on all texts
        tokenizer.train_from_iterator(all_texts, trainer=trainer)
        
        # Save tokenizer
        self.save_tokenizer(tokenizer)
        
        logger.info("Tokenizer training completed successfully")
    
    def save_tokenizer(self, tokenizer: Tokenizer) -> None:
        """
        Save tokenizer to disk.
        
        Args:
            tokenizer: Trained tokenizer instance
        """
        os.makedirs(self.tokenizer_path, exist_ok=True)
        
        # Save tokenizer files
        tokenizer.save(f"{self.tokenizer_path}/tokenizer.json")
        
        # Create Hugging Face compatible tokenizer
        hf_tokenizer = PreTrainedTokenizerFast(
            tokenizer_object=tokenizer,
            pad_token="<pad>",
            unk_token="<unk>",
            bos_token="<s>",
            eos_token="</s>",
            sep_token="<sep>",
            additional_special_tokens=[
                "<vedic>", "<sanskrit>", "<hindi>", "<english>",
                "<question>", "<answer>", "<context>"
            ]
        )
        
        # Save Hugging Face tokenizer
        hf_tokenizer.save_pretrained(self.tokenizer_path)
        
        # Save tokenizer config
        config = {
            "vocab_size": self.vocab_size,
            "model_type": "vedic-gpt",
            "tokenizer_type": "bpe",
            "special_tokens": hf_tokenizer.special_tokens_map,
            "max_length": self.settings.model.max_length
        }
        
        with open(f"{self.tokenizer_path}/tokenizer_config.json", 'w') as f:
            json.dump(config, f, indent=2)
        
        logger.info(f"Tokenizer saved to {self.tokenizer_path}")
    
    def load_tokenizer(self) -> PreTrainedTokenizerFast:
        """
        Load tokenizer from disk.
        
        Returns:
            Loaded tokenizer instance
        """
        if not os.path.exists(self.tokenizer_path):
            raise FileNotFoundError(f"Tokenizer not found at {self.tokenizer_path}")
        
        self.tokenizer = PreTrainedTokenizerFast.from_pretrained(self.tokenizer_path)
        logger.info(f"Tokenizer loaded from {self.tokenizer_path}")
        return self.tokenizer
    
    def tokenize_text(self, text: str, max_length: Optional[int] = None) -> Dict:
        """
        Tokenize text using the loaded tokenizer.
        
        Args:
            text: Input text to tokenize
            max_length: Maximum sequence length
            
        Returns:
            Dictionary with tokenized data
        """
        if self.tokenizer is None:
            self.load_tokenizer()
        
        if max_length is None:
            max_length = self.settings.model.max_length
        
        return self.tokenizer(
            text,
            max_length=max_length,
            padding="max_length",
            truncation=True,
            return_tensors="pt"
        )
    
    def decode_tokens(self, token_ids: Union[List[int], torch.Tensor]) -> str:
        """
        Decode token IDs back to text.
        
        Args:
            token_ids: Token IDs to decode
            
        Returns:
            Decoded text
        """
        if self.tokenizer is None:
            self.load_tokenizer()
        
        if isinstance(token_ids, torch.Tensor):
            token_ids = token_ids.tolist()
        
        return self.tokenizer.decode(token_ids, skip_special_tokens=True)


def prepare_vedic_dataset(
    data_dir: str,
    output_file: str,
    languages: List[str] = ["sanskrit", "hindi", "english"]
) -> None:
    """
    Prepare Vedic dataset for tokenizer training.
    
    Args:
        data_dir: Directory containing Vedic text files
        output_file: Output file path for processed dataset
        languages: List of languages to include
    """
    logger.info(f"Preparing Vedic dataset from {data_dir}")
    
    all_texts = []
    data_dir = Path(data_dir)
    
    # Process different types of Vedic texts
    text_types = {
        "rigveda": "Rigveda hymns and mantras",
        "upanishads": "Upanishadic philosophical texts",
        "gita": "Bhagavad Gita verses and commentary",
        "ayurveda": "Ayurvedic texts and principles",
        "yoga": "Yoga sutras and practices",
        "commentaries": "Traditional commentaries and explanations"
    }
    
    for text_type, description in text_types.items():
        type_dir = data_dir / text_type
        if type_dir.exists():
            logger.info(f"Processing {text_type}: {description}")
            
            for file_path in type_dir.glob("**/*.txt"):
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        text = f.read().strip()
                        if text:
                            # Add language markers
                            if "sanskrit" in languages:
                                all_texts.append(f"<sanskrit> {text}")
                            if "hindi" in languages:
                                all_texts.append(f"<hindi> {text}")
                            if "english" in languages:
                                all_texts.append(f"<english> {text}")
                except Exception as e:
                    logger.warning(f"Error processing {file_path}: {e}")
    
    # Save processed dataset
    with open(output_file, 'w', encoding='utf-8') as f:
        for text in all_texts:
            f.write(text + "\n")
    
    logger.info(f"Dataset prepared with {len(all_texts)} texts saved to {output_file}")


if __name__ == "__main__":
    # Example usage
    tokenizer = VedicTokenizer()
    
    # Prepare dataset
    prepare_vedic_dataset(
        data_dir="./data/vedic_texts",
        output_file="./data/processed_vedic_dataset.txt"
    )
    
    # Train tokenizer
    tokenizer.train_tokenizer(
        text_files=["./data/processed_vedic_dataset.txt"],
        vocab_size=50000
    )
