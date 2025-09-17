"""
Application settings and configuration management.
"""

import os
from typing import Optional
from pydantic import BaseSettings, Field
from dotenv import load_dotenv

load_dotenv()


class DatabaseSettings(BaseSettings):
    """Database configuration settings."""
    
    url: str = Field(default="postgresql://postgres:password@localhost:5432/vedic_ai_db", env="DATABASE_URL")
    host: str = Field(default="localhost", env="DB_HOST")
    port: int = Field(default=5432, env="DB_PORT")
    name: str = Field(default="vedic_ai_db", env="DB_NAME")
    user: str = Field(default="postgres", env="DB_USER")
    password: str = Field(default="password", env="DB_PASSWORD")
    
    class Config:
        env_file = ".env"


class ModelSettings(BaseSettings):
    """Model configuration settings."""
    
    name: str = Field(default="vedic-gpt", env="MODEL_NAME")
    path: str = Field(default="./models/vedic-gpt", env="MODEL_PATH")
    tokenizer_path: str = Field(default="./models/tokenizer", env="TOKENIZER_PATH")
    vocab_size: int = Field(default=50000, env="VOCAB_SIZE")
    max_length: int = Field(default=512, env="MAX_LENGTH")
    hidden_size: int = Field(default=512, env="HIDDEN_SIZE")
    num_layers: int = Field(default=12, env="NUM_LAYERS")
    num_attention_heads: int = Field(default=8, env="NUM_ATTENTION_HEADS")
    dropout: float = Field(default=0.1)
    
    class Config:
        env_file = ".env"


class TrainingSettings(BaseSettings):
    """Training configuration settings."""
    
    batch_size: int = Field(default=4, env="BATCH_SIZE")
    learning_rate: float = Field(default=5e-5, env="LEARNING_RATE")
    num_epochs: int = Field(default=3, env="NUM_EPOCHS")
    warmup_steps: int = Field(default=100, env="WARMUP_STEPS")
    save_steps: int = Field(default=500, env="SAVE_STEPS")
    eval_steps: int = Field(default=500, env="EVAL_STEPS")
    gradient_accumulation_steps: int = Field(default=4, env="GRADIENT_ACCUMULATION_STEPS")
    max_grad_norm: float = Field(default=1.0)
    weight_decay: float = Field(default=0.01)
    
    class Config:
        env_file = ".env"


class APISettings(BaseSettings):
    """API configuration settings."""
    
    host: str = Field(default="0.0.0.0", env="API_HOST")
    port: int = Field(default=8000, env="API_PORT")
    secret_key: str = Field(default="your-secret-key-here", env="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, env="ACCESS_TOKEN_EXPIRE_MINUTES")
    cors_origins: list = Field(default=["http://localhost:3000", "http://localhost:5173"])
    
    class Config:
        env_file = ".env"


class LoggingSettings(BaseSettings):
    """Logging configuration settings."""
    
    level: str = Field(default="INFO", env="LOG_LEVEL")
    file: str = Field(default="./logs/vedic_ai.log", env="LOG_FILE")
    max_size: str = Field(default="10MB")
    backup_count: int = Field(default=5)
    
    class Config:
        env_file = ".env"


class WandBSettings(BaseSettings):
    """Weights & Biases configuration settings."""
    
    project: str = Field(default="vedic-ai", env="WANDB_PROJECT")
    entity: Optional[str] = Field(default=None, env="WANDB_ENTITY")
    enabled: bool = Field(default=True, env="WANDB_ENABLED")
    
    class Config:
        env_file = ".env"


class DeepSpeedSettings(BaseSettings):
    """DeepSpeed configuration settings."""
    
    config_path: str = Field(default="./configs/deepspeed_config.json", env="DEEPSPEED_CONFIG")
    enabled: bool = Field(default=True, env="DEEPSPEED_ENABLED")
    
    class Config:
        env_file = ".env"


class Settings(BaseSettings):
    """Main application settings."""
    
    # Environment
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=False, env="DEBUG")
    
    # Sub-configurations
    database: DatabaseSettings = DatabaseSettings()
    model: ModelSettings = ModelSettings()
    training: TrainingSettings = TrainingSettings()
    api: APISettings = APISettings()
    logging: LoggingSettings = LoggingSettings()
    wandb: WandBSettings = WandBSettings()
    deepspeed: DeepSpeedSettings = DeepSpeedSettings()
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get application settings (singleton pattern)."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
