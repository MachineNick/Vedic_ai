"""
Training controller for Vedic GPT model.
"""

import os
import json
import torch
import wandb
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from torch.utils.data import DataLoader
from transformers import Trainer, TrainingArguments, DataCollatorForLanguageModeling
from datasets import Dataset, load_dataset
from accelerate import Accelerator
from deepspeed import DeepSpeedEngine
from config.settings import get_settings
from models.vedic_gpt import VedicGPT, VedicGPTConfig
from utils.tokenizer import VedicTokenizer
from utils.logger import get_logger, LoggerMixin
from database.models import TrainingLog
from database.connection import get_db

logger = get_logger("training_controller")


class VedicDataCollator:
    """Custom data collator for Vedic text training."""
    
    def __init__(self, tokenizer, mlm: bool = False):
        self.tokenizer = tokenizer
        self.mlm = mlm
        
    def __call__(self, features: List[Dict[str, Any]]) -> Dict[str, torch.Tensor]:
        """
        Collate batch of features.
        
        Args:
            features: List of feature dictionaries
            
        Returns:
            Collated batch
        """
        # Extract input_ids
        input_ids = [f["input_ids"] for f in features]
        
        # Pad sequences
        max_length = max(len(ids) for ids in input_ids)
        padded_input_ids = []
        
        for ids in input_ids:
            # Pad with tokenizer pad token
            padded = ids + [self.tokenizer.pad_token_id] * (max_length - len(ids))
            padded_input_ids.append(padded)
        
        # Convert to tensors
        batch = {
            "input_ids": torch.tensor(padded_input_ids, dtype=torch.long),
            "labels": torch.tensor(padded_input_ids, dtype=torch.long)
        }
        
        return batch


class TrainingController(LoggerMixin):
    """Controller for training Vedic GPT model."""
    
    def __init__(self):
        self.settings = get_settings()
        self.model_config = VedicGPTConfig(
            vocab_size=self.settings.model.vocab_size,
            n_positions=self.settings.model.max_length,
            n_embd=self.settings.model.hidden_size,
            n_layer=self.settings.model.num_layers,
            n_head=self.settings.model.num_attention_heads,
            resid_pdrop=self.settings.model.dropout,
            embd_pdrop=self.settings.model.dropout,
            attn_pdrop=self.settings.model.dropout
        )
        self.tokenizer = None
        self.model = None
        self.trainer = None
        self.accelerator = None
        
    def setup_wandb(self) -> None:
        """Setup Weights & Biases logging."""
        if self.settings.wandb.enabled:
            wandb.init(
                project=self.settings.wandb.project,
                entity=self.settings.wandb.entity,
                config={
                    "model_config": self.model_config.to_dict(),
                    "training_config": {
                        "batch_size": self.settings.training.batch_size,
                        "learning_rate": self.settings.training.learning_rate,
                        "num_epochs": self.settings.training.num_epochs,
                        "warmup_steps": self.settings.training.warmup_steps,
                    }
                }
            )
            self.logger.info("Weights & Biases initialized")
    
    def load_tokenizer(self) -> VedicTokenizer:
        """Load or create tokenizer."""
        self.tokenizer = VedicTokenizer()
        
        if os.path.exists(self.settings.model.tokenizer_path):
            self.logger.info("Loading existing tokenizer")
            self.tokenizer.load_tokenizer()
        else:
            self.logger.warning("Tokenizer not found. Please train tokenizer first.")
            raise FileNotFoundError("Tokenizer not found")
        
        return self.tokenizer
    
    def load_model(self) -> VedicGPT:
        """Load or create model."""
        if os.path.exists(self.settings.model.path):
            self.logger.info("Loading existing model")
            self.model = VedicGPT.from_pretrained(self.settings.model.path)
        else:
            self.logger.info("Creating new model")
            self.model = VedicGPT(self.model_config)
        
        return self.model
    
    def prepare_dataset(
        self,
        data_path: str,
        train_split: float = 0.8,
        val_split: float = 0.1,
        test_split: float = 0.1
    ) -> Tuple[Dataset, Dataset, Dataset]:
        """
        Prepare dataset for training.
        
        Args:
            data_path: Path to training data
            train_split: Training split ratio
            val_split: Validation split ratio
            test_split: Test split ratio
            
        Returns:
            Tuple of (train_dataset, val_dataset, test_dataset)
        """
        self.logger.info(f"Loading dataset from {data_path}")
        
        # Load dataset
        if data_path.endswith('.json'):
            dataset = load_dataset('json', data_files=data_path)['train']
        elif data_path.endswith('.txt'):
            with open(data_path, 'r', encoding='utf-8') as f:
                texts = f.readlines()
            dataset = Dataset.from_dict({"text": texts})
        else:
            raise ValueError("Unsupported data format")
        
        # Tokenize dataset
        def tokenize_function(examples):
            return self.tokenizer.tokenizer(
                examples["text"],
                truncation=True,
                padding=False,
                max_length=self.settings.model.max_length,
                return_tensors=None
            )
        
        tokenized_dataset = dataset.map(
            tokenize_function,
            batched=True,
            remove_columns=dataset.column_names
        )
        
        # Split dataset
        total_size = len(tokenized_dataset)
        train_size = int(total_size * train_split)
        val_size = int(total_size * val_split)
        test_size = total_size - train_size - val_size
        
        train_dataset = tokenized_dataset.select(range(train_size))
        val_dataset = tokenized_dataset.select(range(train_size, train_size + val_size))
        test_dataset = tokenized_dataset.select(range(train_size + val_size, total_size))
        
        self.logger.info(f"Dataset split: train={len(train_dataset)}, val={len(val_dataset)}, test={len(test_dataset)}")
        
        return train_dataset, val_dataset, test_dataset
    
    def setup_training_args(self) -> TrainingArguments:
        """Setup training arguments."""
        training_args = TrainingArguments(
            output_dir=f"{self.settings.model.path}/checkpoints",
            overwrite_output_dir=True,
            num_train_epochs=self.settings.training.num_epochs,
            per_device_train_batch_size=self.settings.training.batch_size,
            per_device_eval_batch_size=self.settings.training.batch_size,
            gradient_accumulation_steps=self.settings.training.gradient_accumulation_steps,
            learning_rate=self.settings.training.learning_rate,
            warmup_steps=self.settings.training.warmup_steps,
            max_grad_norm=self.settings.training.max_grad_norm,
            weight_decay=self.settings.training.weight_decay,
            logging_dir=f"{self.settings.model.path}/logs",
            logging_steps=100,
            save_steps=self.settings.training.save_steps,
            eval_steps=self.settings.training.eval_steps,
            evaluation_strategy="steps",
            save_strategy="steps",
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            report_to="wandb" if self.settings.wandb.enabled else None,
            deepspeed=self.settings.deepspeed.config_path if self.settings.deepspeed.enabled else None,
            fp16=True,
            dataloader_pin_memory=True,
            remove_unused_columns=False,
        )
        
        return training_args
    
    def train_model(
        self,
        train_dataset: Dataset,
        val_dataset: Dataset,
        resume_from_checkpoint: Optional[str] = None
    ) -> None:
        """
        Train the Vedic GPT model.
        
        Args:
            train_dataset: Training dataset
            val_dataset: Validation dataset
            resume_from_checkpoint: Path to checkpoint to resume from
        """
        self.logger.info("Starting model training")
        
        # Setup training arguments
        training_args = self.setup_training_args()
        
        # Setup data collator
        data_collator = VedicDataCollator(self.tokenizer.tokenizer)
        
        # Setup trainer
        self.trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            data_collator=data_collator,
            tokenizer=self.tokenizer.tokenizer,
        )
        
        # Start training
        try:
            if resume_from_checkpoint:
                self.logger.info(f"Resuming training from {resume_from_checkpoint}")
                self.trainer.train(resume_from_checkpoint=resume_from_checkpoint)
            else:
                self.trainer.train()
            
            # Save final model
            self.trainer.save_model()
            self.tokenizer.tokenizer.save_pretrained(self.settings.model.path)
            
            self.logger.info("Training completed successfully")
            
        except Exception as e:
            self.logger.error(f"Training failed: {e}")
            raise
    
    def evaluate_model(self, test_dataset: Dataset) -> Dict[str, float]:
        """
        Evaluate the trained model.
        
        Args:
            test_dataset: Test dataset
            
        Returns:
            Evaluation metrics
        """
        self.logger.info("Evaluating model")
        
        if self.trainer is None:
            raise ValueError("Model not trained yet")
        
        # Run evaluation
        eval_results = self.trainer.evaluate(test_dataset)
        
        # Calculate perplexity
        perplexity = torch.exp(torch.tensor(eval_results["eval_loss"]))
        eval_results["perplexity"] = perplexity.item()
        
        self.logger.info(f"Evaluation results: {eval_results}")
        
        return eval_results
    
    def save_training_log(
        self,
        epoch: int,
        step: int,
        loss: float,
        perplexity: Optional[float] = None,
        learning_rate: Optional[float] = None,
        gradient_norm: Optional[float] = None,
        checkpoint_path: Optional[str] = None
    ) -> None:
        """
        Save training log to database.
        
        Args:
            epoch: Current epoch
            step: Current step
            loss: Current loss
            perplexity: Current perplexity
            learning_rate: Current learning rate
            gradient_norm: Current gradient norm
            checkpoint_path: Path to checkpoint
        """
        db = next(get_db())
        try:
            training_log = TrainingLog(
                model_name=self.settings.model.name,
                epoch=epoch,
                step=step,
                loss=loss,
                perplexity=perplexity,
                learning_rate=learning_rate,
                gradient_norm=gradient_norm,
                checkpoint_path=checkpoint_path
            )
            db.add(training_log)
            db.commit()
        except Exception as e:
            self.logger.error(f"Failed to save training log: {e}")
            db.rollback()
        finally:
            db.close()
    
    def train(
        self,
        data_path: str,
        resume_from_checkpoint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Complete training pipeline.
        
        Args:
            data_path: Path to training data
            resume_from_checkpoint: Path to checkpoint to resume from
            
        Returns:
            Training results
        """
        try:
            # Setup
            self.setup_wandb()
            self.load_tokenizer()
            self.load_model()
            
            # Prepare dataset
            train_dataset, val_dataset, test_dataset = self.prepare_dataset(data_path)
            
            # Train model
            self.train_model(train_dataset, val_dataset, resume_from_checkpoint)
            
            # Evaluate model
            eval_results = self.evaluate_model(test_dataset)
            
            # Log results
            if self.settings.wandb.enabled:
                wandb.log(eval_results)
                wandb.finish()
            
            return {
                "status": "success",
                "model_path": self.settings.model.path,
                "evaluation_results": eval_results
            }
            
        except Exception as e:
            self.logger.error(f"Training pipeline failed: {e}")
            if self.settings.wandb.enabled:
                wandb.finish()
            return {
                "status": "error",
                "error": str(e)
            }
