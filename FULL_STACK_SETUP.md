# Vedic AI - Full Stack Setup Guide

This guide will help you set up and run the complete Vedic AI application with both the React frontend and Python backend.

## 🏗️ Architecture Overview

```
Vedic AI Full Stack
├── Frontend (React + Vite + TailwindCSS)
│   ├── Beautiful Vedic-themed chat interface
│   ├── Real-time communication with backend
│   └── Local storage for conversation persistence
└── Backend (Python + FastAPI + PyTorch)
    ├── Custom Vedic GPT model
    ├── Multilingual tokenizer (Sanskrit, Hindi, English)
    ├── PostgreSQL database
    └── RESTful API with comprehensive endpoints
```

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
# Run the automated startup script
start-vedic-ai.bat
```

**Linux/Mac:**
```bash
# Make script executable and run
chmod +x start-vedic-ai.sh
./start-vedic-ai.sh
```

### Option 2: Manual Setup

#### 1. Backend Setup

```bash
# Navigate to backend directory
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Setup environment variables
cp env.example .env
# Edit .env with your configuration

# Setup database (PostgreSQL required)
python scripts/setup_database.py

# Train tokenizer (optional - for custom tokenizer)
python scripts/train_tokenizer.py

# Start backend server
python main.py
```

#### 2. Frontend Setup

```bash
# Navigate to root directory
cd ..

# Install frontend dependencies
npm install

# Setup environment variables
cp env.example .env
# Edit .env with your configuration

# Start frontend development server
npm run dev
```

## 🔧 Configuration

### Backend Configuration (`backend/.env`)

```env
# Database Configuration
DATABASE_URL=postgresql://username:password@localhost:5432/vedic_ai_db
DB_HOST=localhost
DB_PORT=5432
DB_NAME=vedic_ai_db
DB_USER=username
DB_PASSWORD=password

# Model Configuration
MODEL_NAME=vedic-gpt
MODEL_PATH=./models/vedic-gpt
TOKENIZER_PATH=./models/tokenizer
VOCAB_SIZE=50000
MAX_LENGTH=512
HIDDEN_SIZE=512
NUM_LAYERS=12
NUM_ATTENTION_HEADS=8

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
SECRET_KEY=your-secret-key-here

# Training Configuration
BATCH_SIZE=4
LEARNING_RATE=5e-5
NUM_EPOCHS=3
```

### Frontend Configuration (`.env`)

```env
# Backend API Configuration
VITE_API_URL=http://localhost:8000/api

# Feature Flags
VITE_ENABLE_FEEDBACK=true
VITE_ENABLE_HISTORY=true
VITE_ENABLE_SEARCH=true
VITE_ENABLE_HEALTH_CHECK=true

# UI Configuration
VITE_DEFAULT_LANGUAGE=english
VITE_MAX_MESSAGE_LENGTH=1000
VITE_DEFAULT_TEMPERATURE=0.7
VITE_DEFAULT_TOP_P=0.9
```

## 📊 Database Setup

### PostgreSQL Installation

**Windows:**
1. Download PostgreSQL from https://www.postgresql.org/download/windows/
2. Install with default settings
3. Remember the password you set for the postgres user

**Linux (Ubuntu/Debian):**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

**macOS:**
```bash
brew install postgresql
brew services start postgresql
```

### Database Configuration

```bash
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE vedic_ai_db;

# Create user (optional)
CREATE USER vedic_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE vedic_ai_db TO vedic_user;

# Exit psql
\q
```

## 🧠 Model Training

### 1. Prepare Training Data

Create a directory structure for your Vedic texts:

```
backend/data/vedic_texts/
├── rigveda/
│   ├── hymns.txt
│   └── mantras.txt
├── upanishads/
│   ├── katha.txt
│   └── mundaka.txt
├── gita/
│   ├── verses.txt
│   └── commentary.txt
├── ayurveda/
│   ├── principles.txt
│   └── treatments.txt
└── yoga/
    ├── sutras.txt
    └── practices.txt
```

### 2. Train Tokenizer

```bash
cd backend
python scripts/train_tokenizer.py
```

### 3. Train Model

```bash
# Start training via API
curl -X POST "http://localhost:8000/api/training/start" \
  -H "Content-Type: application/json" \
  -d '{"data_path": "./data/processed_vedic_dataset.txt"}'

# Check training status
curl "http://localhost:8000/api/training/status"
```

## 🌐 API Endpoints

### Inference Endpoints
- `POST /api/predict` - Generate Vedic AI response
- `GET /api/history` - Get conversation history
- `POST /api/feedback` - Submit feedback
- `GET /api/topics` - Get available topics
- `GET /api/search` - Search topics

### Training Endpoints
- `POST /api/training/start` - Start model training
- `GET /api/training/status` - Get training status
- `POST /api/training/stop` - Stop training
- `GET /api/training/checkpoints` - List checkpoints

### Health Endpoints
- `GET /api/health` - Basic health check
- `GET /api/health/detailed` - Detailed system status
- `GET /api/health/metrics` - System metrics

## 🔍 Testing the Connection

### 1. Backend Health Check

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "service": "vedic-ai-backend"
}
```

### 2. Frontend Connection Test

1. Open http://localhost:5173
2. Check the backend status indicator in the UI
3. Try sending a test message

### 3. API Documentation

Visit http://localhost:8000/docs for interactive API documentation.

## 🐛 Troubleshooting

### Common Issues

#### Backend Won't Start
- Check if PostgreSQL is running
- Verify database credentials in `.env`
- Ensure all Python dependencies are installed
- Check if port 8000 is available

#### Frontend Can't Connect to Backend
- Verify backend is running on http://localhost:8000
- Check `VITE_API_URL` in frontend `.env`
- Ensure CORS is properly configured
- Check browser console for errors

#### Database Connection Issues
- Verify PostgreSQL is running
- Check database credentials
- Ensure database exists
- Run `python scripts/setup_database.py`

#### Model Training Issues
- Ensure training data is properly formatted
- Check available disk space
- Verify GPU availability (if using GPU training)
- Check training logs in `backend/logs/`

### Logs and Debugging

**Backend Logs:**
```bash
# View backend logs
tail -f backend/logs/vedic_ai.log

# View training logs
tail -f backend/logs/training.log
```

**Frontend Logs:**
- Open browser developer tools (F12)
- Check Console tab for errors
- Check Network tab for API requests

## 🚀 Production Deployment

### Backend Deployment

1. **Environment Setup:**
   ```bash
   export ENVIRONMENT=production
   export DEBUG=false
   ```

2. **Database Migration:**
   ```bash
   cd backend
   alembic upgrade head
   ```

3. **Start with Gunicorn:**
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
   ```

### Frontend Deployment

1. **Build for Production:**
   ```bash
   npm run build
   ```

2. **Deploy to Static Hosting:**
   - Upload `dist/` folder to your hosting service
   - Configure environment variables
   - Set up proper CORS headers

## 📈 Monitoring

### Health Monitoring
- Backend health: http://localhost:8000/api/health/detailed
- System metrics: http://localhost:8000/api/health/metrics
- Training status: http://localhost:8000/api/training/status

### Logs
- Application logs: `backend/logs/vedic_ai.log`
- Training logs: `backend/logs/training.log`
- API logs: `backend/logs/api.log`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Support

If you encounter any issues:

1. Check the troubleshooting section above
2. Review the logs for error messages
3. Check the API documentation at http://localhost:8000/docs
4. Create an issue in the repository

---

**Happy coding with Vedic AI! 🕉️**
