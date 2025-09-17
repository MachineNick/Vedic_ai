# Vedic AI - Testing & Verification Guide

This guide will help you verify that all components of the Vedic AI system are running correctly.

## 🔍 Quick Health Check

### 1. Check if Backend is Running

**Method 1: Browser Check**
- Open: http://localhost:8000/api/health
- Expected: `{"status": "healthy", "service": "vedic-ai-backend"}`

**Method 2: Command Line**
```bash
curl http://localhost:8000/api/health
```

**Method 3: PowerShell (Windows)**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/api/health" -Method GET
```

### 2. Check if Frontend is Running

**Method 1: Browser Check**
- Open: http://localhost:5173
- Expected: Vedic AI chat interface loads

**Method 2: Check Console**
- Open browser developer tools (F12)
- Look for any error messages in Console tab

### 3. Check Database Connection

**Method 1: API Check**
- Open: http://localhost:8000/api/health/detailed
- Look for database status in the response

**Method 2: Direct Database Check**
```bash
# Connect to PostgreSQL
psql -U postgres -d vedic_ai_db -c "SELECT version();"
```

## 🧪 Comprehensive Testing

### Backend API Tests

#### 1. Health Check
```bash
curl -X GET "http://localhost:8000/api/health"
```

#### 2. Detailed Health Check
```bash
curl -X GET "http://localhost:8000/api/health/detailed"
```

#### 3. Get Topics
```bash
curl -X GET "http://localhost:8000/api/topics"
```

#### 4. Test Prediction (if model is trained)
```bash
curl -X POST "http://localhost:8000/api/predict" \
  -H "Content-Type: application/json" \
  -d '{"query": "What is Ayurveda?", "max_length": 100}'
```

#### 5. Get History
```bash
curl -X GET "http://localhost:8000/api/history?limit=5"
```

### Frontend Tests

#### 1. Backend Connection Test
1. Open http://localhost:5173
2. Look for backend status indicator in the UI
3. Should show "Backend Connected" or similar

#### 2. Send Test Message
1. Type a test message: "What is Ayurveda?"
2. Press Enter or click Send
3. Should receive a response (or fallback message if backend unavailable)

#### 3. Check Browser Console
1. Open Developer Tools (F12)
2. Go to Console tab
3. Look for any error messages
4. Check Network tab for API requests

## 🐛 Troubleshooting Common Issues

### Backend Not Starting

**Check Python Installation:**
```bash
python --version
# Should show Python 3.8+
```

**Check Dependencies:**
```bash
cd backend
pip list | grep -E "(fastapi|torch|transformers)"
```

**Check Port Availability:**
```bash
# Windows
netstat -an | findstr :8000

# Linux/Mac
lsof -i :8000
```

### Frontend Not Connecting

**Check Backend URL:**
- Verify `VITE_API_URL=http://localhost:8000/api` in `.env`
- Check if backend is actually running on port 8000

**Check CORS:**
- Look for CORS errors in browser console
- Backend should allow frontend origin

### Database Issues

**Check PostgreSQL:**
```bash
# Windows
services.msc
# Look for PostgreSQL service

# Linux
sudo systemctl status postgresql

# Mac
brew services list | grep postgresql
```

**Test Database Connection:**
```bash
psql -U postgres -d vedic_ai_db -c "SELECT 1;"
```

## 📊 System Status Dashboard

### Backend Status
- **API Health**: http://localhost:8000/api/health
- **System Metrics**: http://localhost:8000/api/health/metrics
- **API Documentation**: http://localhost:8000/docs

### Frontend Status
- **Application**: http://localhost:5173
- **Backend Status**: Check UI indicator
- **Console Logs**: Browser Developer Tools

### Database Status
- **Connection**: Via backend health check
- **Tables**: Check if tables exist
- **Data**: Verify sample data is present

## 🔧 Manual Verification Steps

### Step 1: Start Backend
```bash
cd backend
python main.py
```
**Expected Output:**
```
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 2: Start Frontend
```bash
npm run dev
```
**Expected Output:**
```
  VITE v4.5.0  ready in 14070 ms
  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.0.103:5173/
```

### Step 3: Test Connection
1. Open http://localhost:5173
2. Check backend status indicator
3. Send a test message
4. Verify response

### Step 4: Check Logs
**Backend Logs:**
```bash
tail -f backend/logs/vedic_ai.log
```

**Frontend Logs:**
- Browser Developer Tools → Console

## 🚨 Error Codes & Solutions

### Backend Errors

**Error: "Module not found"**
```bash
cd backend
pip install -r requirements.txt
```

**Error: "Database connection failed"**
- Check PostgreSQL is running
- Verify database credentials in `.env`
- Run `python scripts/setup_database.py`

**Error: "Port 8000 already in use"**
```bash
# Find process using port 8000
netstat -ano | findstr :8000
# Kill the process
taskkill /PID <PID> /F
```

### Frontend Errors

**Error: "Cannot connect to backend"**
- Check if backend is running
- Verify `VITE_API_URL` in `.env`
- Check CORS configuration

**Error: "Module not found"**
```bash
npm install
```

## ✅ Success Indicators

### Backend Running Successfully
- ✅ Server starts without errors
- ✅ Health check returns 200 OK
- ✅ API documentation accessible
- ✅ Database connection established

### Frontend Running Successfully
- ✅ Development server starts
- ✅ UI loads without errors
- ✅ Backend status shows "Connected"
- ✅ Can send messages and receive responses

### Full System Working
- ✅ Frontend connects to backend
- ✅ Messages are processed
- ✅ Responses are generated
- ✅ History is stored
- ✅ Feedback can be submitted

## 📞 Getting Help

If you encounter issues:

1. **Check Logs**: Review backend and frontend logs
2. **Verify Configuration**: Ensure all environment variables are set
3. **Test Components**: Use the individual tests above
4. **Check Dependencies**: Ensure all packages are installed
5. **Review Documentation**: Check API docs at http://localhost:8000/docs

---

**Remember**: The system is designed to work even if the backend is unavailable, showing helpful fallback messages to users.
