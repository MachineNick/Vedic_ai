"""
Script to train the Vedic tokenizer.
"""

import os
import sys
from pathlib import Path

# Add the backend directory to Python path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from utils.tokenizer import VedicTokenizer, prepare_vedic_dataset
from utils.logger import setup_logger, get_logger

# Setup logging
setup_logger()
logger = get_logger("train_tokenizer")


def main():
    """Main function to train tokenizer."""
    logger.info("Starting Vedic tokenizer training...")
    
    # Prepare dataset
    data_dir = "./data/vedic_texts"
    output_file = "./data/processed_vedic_dataset.txt"
    
    if not os.path.exists(data_dir):
        logger.error(f"Data directory not found: {data_dir}")
        logger.info("Please create the data directory and add Vedic text files")
        return
    
    # Prepare dataset
    prepare_vedic_dataset(
        data_dir=data_dir,
        output_file=output_file,
        languages=["sanskrit", "hindi", "english"]
    )
    
    # Train tokenizer
    tokenizer = VedicTokenizer()
    tokenizer.train_tokenizer(
        text_files=[output_file],
        vocab_size=50000
    )
    
    logger.info("Tokenizer training completed successfully!")


if __name__ == "__main__":
    main()
