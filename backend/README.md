# Vedic AI Backend

A comprehensive Python backend system for Vedic AI with LLM trained on Vedic texts and scriptures.

## Features

- **Custom GPT Model**: PyTorch-based Vedic GPT with multilingual support (Sanskrit, Hindi, English)
- **Advanced Tokenizer**: Custom tokenizer trained on Vedic texts using SentencePiece
- **Training Pipeline**: DeepSpeed-integrated training with Weights & Biases logging
- **Inference Engine**: LangChain-integrated inference with intent detection
- **Database Integration**: PostgreSQL with SQLAlchemy for storing queries, responses, and feedback
- **FastAPI Backend**: Production-ready REST API with comprehensive endpoints
- **Modular Architecture**: Clean MVC-like structure with separation of concerns

## Quick Start

### 1. Installation

```bash
# Clone the repository
git clone <repository-url>
cd vedic_ai/backend

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp env.example .env
# Edit .env with your configuration
```

### 2. Database Setup

```bash
# Start PostgreSQL (using Docker)
docker run --name vedic-postgres -e POSTGRES_PASSWORD=password -e POSTGRES_DB=vedic_ai_db -p 5432:5432 -d postgres

# Setup database
python scripts/setup_database.py
```

### 3. Train Tokenizer

```bash
# Prepare Vedic texts in data/vedic_texts/
# Then train tokenizer
python scripts/train_tokenizer.py
```

### 4. Train Model

```bash
# Start training
curl -X POST "http://localhost:8000/api/training/start" \
  -H "Content-Type: application/json" \
  -d '{"data_path": "./data/processed_vedic_dataset.txt"}'
```

### 5. Start API Server

```bash
python main.py
```

## API Endpoints

### Inference
- `POST /api/predict` - Generate Vedic AI response
- `GET /api/history` - Get conversation history
- `POST /api/feedback` - Submit feedback
- `GET /api/topics` - Get available topics
- `GET /api/search` - Search topics

### Training
- `POST /api/training/start` - Start model training
- `GET /api/training/status` - Get training status
- `POST /api/training/stop` - Stop training
- `GET /api/training/checkpoints` - List checkpoints

### Health
- `GET /api/health` - Health check
- `GET /api/health/detailed` - Detailed system status

## Architecture

```
backend/
├── config/           # Configuration management
├── controllers/      # Training and inference logic
├── database/         # Database models and connection
├── models/           # PyTorch model definitions
├── routes/           # FastAPI route definitions
├── utils/            # Utilities and helpers
├── scripts/          # Setup and training scripts
└── main.py          # Application entry point
```

## Configuration

Edit `.env` file for configuration:

```env
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/vedic_ai_db

# Model
MODEL_NAME=vedic-gpt
VOCAB_SIZE=50000
MAX_LENGTH=512
HIDDEN_SIZE=512
NUM_LAYERS=12

# Training
BATCH_SIZE=4
LEARNING_RATE=5e-5
NUM_EPOCHS=3

# API
API_HOST=0.0.0.0
API_PORT=8000
```

## Development

### Adding New Features

1. **New Model Architecture**: Add to `models/`
2. **New API Endpoints**: Add to `routes/`
3. **New Utilities**: Add to `utils/`
4. **Database Changes**: Update `database/models.py`

### Testing

```bash
# Run tests
pytest tests/

# Check code quality
black .
flake8 .
mypy .
```

## Production Deployment

1. **Environment Setup**:
   ```bash
   export ENVIRONMENT=production
   export DEBUG=false
   ```

2. **Database Migration**:
   ```bash
   alembic upgrade head
   ```

3. **Start with Gunicorn**:
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

## Monitoring

- **Logs**: Check `logs/` directory
- **Metrics**: Available at `/api/health/metrics`
- **Training**: Monitor via Weights & Biases (if enabled)

## Contributing

1. Follow the existing code structure
2. Add tests for new features
3. Update documentation
4. Ensure type hints and docstrings

## License

MIT License
