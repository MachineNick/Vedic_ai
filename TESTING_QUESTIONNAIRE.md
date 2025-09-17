# Vedic AI - Comprehensive Testing Questionnaire

Use this questionnaire to systematically test all features of the Vedic AI system.

## 🚀 Pre-Testing Setup

### Step 1: Create Mock Database
```bash
cd backend
python scripts/create_mock_database.py
```

### Step 2: Start Backend
```bash
python main.py
```

### Step 3: Start Frontend
```bash
# In another terminal
cd ..
npm run dev
```

---

## 📋 Testing Checklist

### ✅ Backend Health Checks

#### Test 1: Basic Health Check
- [ ] **URL**: http://localhost:8000/api/health
- [ ] **Expected**: `{"status": "healthy", "service": "vedic-ai-backend"}`
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 2: Detailed Health Check
- [ ] **URL**: http://localhost:8000/api/health/detailed
- [ ] **Expected**: Detailed system status with database, model, and system info
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 3: System Metrics
- [ ] **URL**: http://localhost:8000/api/health/metrics
- [ ] **Expected**: CPU, memory, disk usage, database status
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 🧠 AI Inference Tests

#### Test 4: Basic Query - Ayurveda
- [ ] **Query**: "What is Ayurveda?"
- [ ] **Expected Intent**: ayurveda
- [ ] **Expected Response**: Information about Ayurvedic medicine
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 5: Yoga Query
- [ ] **Query**: "How do I start practicing yoga?"
- [ ] **Expected Intent**: yoga
- [ ] **Expected Response**: Practical yoga guidance
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 6: Sanskrit Query
- [ ] **Query**: "What is the meaning of Om?"
- [ ] **Expected Intent**: sanskrit or spiritual
- [ ] **Expected Response**: Explanation of Om/AUM
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 7: Spiritual Query
- [ ] **Query**: "Explain the concept of dharma"
- [ ] **Expected Intent**: spiritual
- [ ] **Expected Response**: Philosophical explanation of dharma
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 8: Complex Query
- [ ] **Query**: "What are the three doshas in Ayurveda and how do they affect health?"
- [ ] **Expected Intent**: ayurveda
- [ ] **Expected Response**: Detailed explanation of Vata, Pitta, Kapha
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 📚 Knowledge Base Tests

#### Test 9: Topics Endpoint
- [ ] **URL**: http://localhost:8000/api/topics
- [ ] **Expected**: List of Vedic topics and categories
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 10: Search Functionality
- [ ] **Query**: "meditation"
- [ ] **URL**: http://localhost:8000/api/search?query=meditation
- [ ] **Expected**: Search results related to meditation
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 11: Search with Category
- [ ] **Query**: "yoga" with category "Health & Wellness"
- [ ] **URL**: http://localhost:8000/api/search?query=yoga&category=Health%20%26%20Wellness
- [ ] **Expected**: Filtered search results
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 💬 Conversation Management Tests

#### Test 12: Conversation History
- [ ] **URL**: http://localhost:8000/api/history?limit=5
- [ ] **Expected**: List of recent conversations
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 13: History with User ID
- [ ] **URL**: http://localhost:8000/api/history?user_id=1&limit=10
- [ ] **Expected**: User-specific conversation history
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 👍 Feedback System Tests

#### Test 14: Submit Positive Feedback
- [ ] **Method**: POST to /api/feedback
- [ ] **Data**: `{"response_id": 1, "rating": 5, "is_helpful": true, "feedback_text": "Excellent response!"}`
- [ ] **Expected**: Success message
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 15: Submit Negative Feedback
- [ ] **Method**: POST to /api/feedback
- [ ] **Data**: `{"response_id": 2, "rating": 2, "is_helpful": false, "feedback_text": "Not very helpful"}`
- [ ] **Expected**: Success message
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 🎯 Intent Detection Tests

#### Test 16: Intent Detection - Ayurveda
- [ ] **URL**: http://localhost:8000/api/intent/What%20are%20the%20doshas?
- [ ] **Expected**: `{"intent": "ayurveda", "confidence": >0.7}`
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 17: Intent Detection - Yoga
- [ ] **URL**: http://localhost:8000/api/intent/How%20do%20I%20practice%20meditation?
- [ ] **Expected**: `{"intent": "yoga", "confidence": >0.7}`
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 18: Intent Detection - Sanskrit
- [ ] **URL**: http://localhost:8000/api/intent/What%20does%20Namaste%20mean?
- [ ] **Expected**: `{"intent": "sanskrit", "confidence": >0.7}`
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 🖥️ Frontend Integration Tests

#### Test 19: Frontend Loads
- [ ] **URL**: http://localhost:5173
- [ ] **Expected**: Vedic AI chat interface loads without errors
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 20: Backend Connection Status
- [ ] **Check**: Backend status indicator in UI
- [ ] **Expected**: Shows "Connected" or similar
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 21: Send Message from Frontend
- [ ] **Action**: Type "What is Ayurveda?" and send
- [ ] **Expected**: Receive AI response
- [ ] **Response Time**: < 5 seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 22: Topics Display
- [ ] **Action**: Check if topics are displayed in UI
- [ ] **Expected**: List of Vedic topics visible
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 23: Search Functionality
- [ ] **Action**: Use search feature in UI
- [ ] **Expected**: Search results displayed
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 24: History Display
- [ ] **Action**: Check conversation history in UI
- [ ] **Expected**: Previous conversations visible
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 25: Feedback Submission
- [ ] **Action**: Submit feedback through UI
- [ ] **Expected**: Feedback submitted successfully
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 🔧 Error Handling Tests

#### Test 26: Invalid Query
- [ ] **Query**: ""
- [ ] **Expected**: Appropriate error message
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 27: Very Long Query
- [ ] **Query**: Very long text (1000+ characters)
- [ ] **Expected**: Handled gracefully
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 28: Special Characters
- [ ] **Query**: "What is @#$%^&*()?"
- [ ] **Expected**: Handled appropriately
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 29: Non-English Query
- [ ] **Query**: "आयुर्वेद क्या है?" (Hindi)
- [ ] **Expected**: Appropriate response or language detection
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 📊 Performance Tests

#### Test 30: Response Time
- [ ] **Test**: Send 10 queries and measure response times
- [ ] **Expected**: Average response time < 3 seconds
- [ ] **Actual**: ___ seconds
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 31: Concurrent Requests
- [ ] **Test**: Send 5 simultaneous requests
- [ ] **Expected**: All requests handled successfully
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 32: Memory Usage
- [ ] **Check**: Monitor backend memory usage during testing
- [ ] **Expected**: Stable memory usage
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

### 🗄️ Database Tests

#### Test 33: Database Connection
- [ ] **Check**: Database connectivity in health check
- [ ] **Expected**: Database status shows "connected"
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 34: Data Persistence
- [ ] **Test**: Send query, check if stored in database
- [ ] **Expected**: Query and response stored correctly
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

#### Test 35: Mock Data Verification
- [ ] **Check**: Verify mock data was created
- [ ] **Expected**: Users, queries, responses, feedback present
- [ ] **Status**: Pass/Fail
- [ ] **Notes**: 

---

## 🎯 Sample Test Queries

Use these queries to test different aspects of the system:

### Ayurveda Queries
1. "What is Ayurveda?"
2. "Tell me about the three doshas"
3. "How can I balance my Vata dosha?"
4. "What are some Ayurvedic herbs for digestion?"
5. "Explain the concept of Agni in Ayurveda"

### Yoga Queries
1. "How do I start practicing yoga?"
2. "What are the benefits of meditation?"
3. "Explain the eight limbs of yoga"
4. "What is the difference between Hatha and Vinyasa yoga?"
5. "How do I practice pranayama?"

### Sanskrit Queries
1. "What is the meaning of Om?"
2. "How do I pronounce Sanskrit words correctly?"
3. "What does Namaste mean?"
4. "Explain the Gayatri Mantra"
5. "What are the Sanskrit names for the chakras?"

### Spiritual Queries
1. "Explain the concept of dharma"
2. "What is karma and how does it work?"
3. "Tell me about the Bhagavad Gita"
4. "What is the meaning of moksha?"
5. "How do I practice bhakti yoga?"

### General Vedic Queries
1. "What are the Vedas?"
2. "Tell me about Vedic rituals"
3. "What is the significance of Vedic mantras?"
4. "Explain the Vedic concept of time"
5. "What are the main Vedic deities?"

---

## 📈 Test Results Summary

### Overall Status: ✅ Pass / ❌ Fail

**Backend Tests**: ___/35 passed
**Frontend Tests**: ___/7 passed
**Integration Tests**: ___/5 passed
**Performance Tests**: ___/3 passed

### Key Issues Found:
1. 
2. 
3. 

### Recommendations:
1. 
2. 
3. 

---

## 🚨 Troubleshooting Quick Reference

### Backend Not Starting
- Check Python version (3.8+)
- Install dependencies: `pip install -r requirements.txt`
- Check port 8000 availability
- Verify database connection

### Frontend Not Connecting
- Check if backend is running
- Verify `VITE_API_URL` in `.env`
- Check browser console for errors
- Verify CORS configuration

### Database Issues
- Check PostgreSQL is running
- Verify database credentials
- Run `python scripts/setup_database.py`
- Check database permissions

### API Errors
- Check backend logs: `tail -f backend/logs/vedic_ai.log`
- Verify API endpoints: http://localhost:8000/docs
- Check request format and parameters
- Verify authentication if required

---

**Test Completed By**: ________________
**Date**: ________________
**System Version**: ________________
**Notes**: ________________
