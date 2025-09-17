"""
Metrics tracking and evaluation utilities.
"""

import time
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from utils.logger import get_logger

logger = get_logger("metrics")


@dataclass
class TrainingMetrics:
    """Training metrics data class."""
    epoch: int
    step: int
    loss: float
    perplexity: Optional[float] = None
    learning_rate: Optional[float] = None
    gradient_norm: Optional[float] = None
    tokens_per_second: Optional[float] = None
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()


@dataclass
class InferenceMetrics:
    """Inference metrics data class."""
    query_id: int
    response_id: int
    processing_time: float
    input_length: int
    output_length: int
    tokens_per_second: Optional[float] = None
    confidence_score: Optional[float] = None
    intent: Optional[str] = None
    timestamp: float = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        
        if self.processing_time > 0:
            self.tokens_per_second = (self.input_length + self.output_length) / self.processing_time


class MetricsTracker:
    """Metrics tracking and aggregation."""
    
    def __init__(self):
        self.training_metrics: List[TrainingMetrics] = []
        self.inference_metrics: List[InferenceMetrics] = []
        self.start_time = time.time()
    
    def add_training_metric(self, metric: TrainingMetrics) -> None:
        """Add training metric."""
        self.training_metrics.append(metric)
        logger.debug(f"Added training metric: epoch={metric.epoch}, step={metric.step}, loss={metric.loss}")
    
    def add_inference_metric(self, metric: InferenceMetrics) -> None:
        """Add inference metric."""
        self.inference_metrics.append(metric)
        logger.debug(f"Added inference metric: query_id={metric.query_id}, processing_time={metric.processing_time}")
    
    def get_training_summary(self) -> Dict[str, Any]:
        """Get training metrics summary."""
        if not self.training_metrics:
            return {"message": "No training metrics available"}
        
        latest_metric = self.training_metrics[-1]
        all_losses = [m.loss for m in self.training_metrics]
        all_perplexities = [m.perplexity for m in self.training_metrics if m.perplexity is not None]
        
        summary = {
            "total_steps": len(self.training_metrics),
            "current_epoch": latest_metric.epoch,
            "current_step": latest_metric.step,
            "latest_loss": latest_metric.loss,
            "average_loss": sum(all_losses) / len(all_losses),
            "min_loss": min(all_losses),
            "max_loss": max(all_losses),
            "latest_perplexity": latest_metric.perplexity,
            "average_perplexity": sum(all_perplexities) / len(all_perplexities) if all_perplexities else None,
            "latest_learning_rate": latest_metric.learning_rate,
            "latest_gradient_norm": latest_metric.gradient_norm,
            "training_time": time.time() - self.start_time
        }
        
        return summary
    
    def get_inference_summary(self) -> Dict[str, Any]:
        """Get inference metrics summary."""
        if not self.inference_metrics:
            return {"message": "No inference metrics available"}
        
        all_processing_times = [m.processing_time for m in self.inference_metrics]
        all_tokens_per_second = [m.tokens_per_second for m in self.inference_metrics if m.tokens_per_second is not None]
        all_confidence_scores = [m.confidence_score for m in self.inference_metrics if m.confidence_score is not None]
        
        # Intent distribution
        intent_counts = {}
        for metric in self.inference_metrics:
            if metric.intent:
                intent_counts[metric.intent] = intent_counts.get(metric.intent, 0) + 1
        
        summary = {
            "total_queries": len(self.inference_metrics),
            "average_processing_time": sum(all_processing_times) / len(all_processing_times),
            "min_processing_time": min(all_processing_times),
            "max_processing_time": max(all_processing_times),
            "average_tokens_per_second": sum(all_tokens_per_second) / len(all_tokens_per_second) if all_tokens_per_second else None,
            "average_confidence_score": sum(all_confidence_scores) / len(all_confidence_scores) if all_confidence_scores else None,
            "intent_distribution": intent_counts,
            "uptime": time.time() - self.start_time
        }
        
        return summary
    
    def get_latest_metrics(self, count: int = 10) -> Dict[str, List[Dict[str, Any]]]:
        """Get latest metrics."""
        latest_training = [asdict(m) for m in self.training_metrics[-count:]]
        latest_inference = [asdict(m) for m in self.inference_metrics[-count:]]
        
        return {
            "training": latest_training,
            "inference": latest_inference
        }
    
    def export_metrics(self, filepath: str) -> None:
        """Export metrics to JSON file."""
        export_data = {
            "training_metrics": [asdict(m) for m in self.training_metrics],
            "inference_metrics": [asdict(m) for m in self.inference_metrics],
            "training_summary": self.get_training_summary(),
            "inference_summary": self.get_inference_summary(),
            "export_timestamp": time.time()
        }
        
        with open(filepath, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Metrics exported to {filepath}")
    
    def clear_metrics(self) -> None:
        """Clear all metrics."""
        self.training_metrics.clear()
        self.inference_metrics.clear()
        self.start_time = time.time()
        logger.info("Metrics cleared")


class ModelEvaluator:
    """Model evaluation utilities."""
    
    @staticmethod
    def calculate_perplexity(logits: Any, labels: Any) -> float:
        """
        Calculate perplexity from model logits and labels.
        
        Args:
            logits: Model output logits
            labels: Ground truth labels
            
        Returns:
            Perplexity value
        """
        import torch
        import torch.nn.functional as F
        
        # Calculate cross-entropy loss
        loss = F.cross_entropy(logits.view(-1, logits.size(-1)), labels.view(-1), reduction='mean')
        
        # Calculate perplexity
        perplexity = torch.exp(loss).item()
        
        return perplexity
    
    @staticmethod
    def calculate_bleu_score(predictions: List[str], references: List[str]) -> float:
        """
        Calculate BLEU score for generated text.
        
        Args:
            predictions: Generated text predictions
            references: Reference text
            
        Returns:
            BLEU score
        """
        try:
            from nltk.translate.bleu_score import sentence_bleu, SmoothingFunction
            
            if not predictions or not references:
                return 0.0
            
            # Tokenize texts
            pred_tokens = [pred.split() for pred in predictions]
            ref_tokens = [[ref.split()] for ref in references]
            
            # Calculate BLEU score with smoothing
            smoothing = SmoothingFunction().method1
            bleu_scores = []
            
            for pred, ref in zip(pred_tokens, ref_tokens):
                score = sentence_bleu(ref, pred, smoothing_function=smoothing)
                bleu_scores.append(score)
            
            return sum(bleu_scores) / len(bleu_scores)
            
        except ImportError:
            logger.warning("NLTK not available for BLEU score calculation")
            return 0.0
        except Exception as e:
            logger.error(f"Error calculating BLEU score: {e}")
            return 0.0
    
    @staticmethod
    def calculate_rouge_score(predictions: List[str], references: List[str]) -> Dict[str, float]:
        """
        Calculate ROUGE scores for generated text.
        
        Args:
            predictions: Generated text predictions
            references: Reference text
            
        Returns:
            Dictionary of ROUGE scores
        """
        try:
            from rouge_score import rouge_scorer
            
            if not predictions or not references:
                return {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
            
            scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
            rouge_scores = {"rouge1": [], "rouge2": [], "rougeL": []}
            
            for pred, ref in zip(predictions, references):
                scores = scorer.score(ref, pred)
                rouge_scores["rouge1"].append(scores['rouge1'].fmeasure)
                rouge_scores["rouge2"].append(scores['rouge2'].fmeasure)
                rouge_scores["rougeL"].append(scores['rougeL'].fmeasure)
            
            # Calculate averages
            avg_scores = {}
            for metric, scores in rouge_scores.items():
                avg_scores[metric] = sum(scores) / len(scores)
            
            return avg_scores
            
        except ImportError:
            logger.warning("rouge-score not available for ROUGE score calculation")
            return {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}
        except Exception as e:
            logger.error(f"Error calculating ROUGE scores: {e}")
            return {"rouge1": 0.0, "rouge2": 0.0, "rougeL": 0.0}


# Global metrics tracker instance
metrics_tracker = MetricsTracker()


def get_metrics_tracker() -> MetricsTracker:
    """Get global metrics tracker instance."""
    return metrics_tracker
