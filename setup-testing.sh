#!/bin/bash

echo "Setting up Vedic AI for testing..."
echo

# Step 1: Create mock database
echo "Step 1: Creating mock database..."
cd backend
python scripts/create_mock_database.py
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to create mock database"
    exit 1
fi

echo
echo "Step 2: Starting backend server..."
python main.py &
BACKEND_PID=$!

echo
echo "Step 3: Waiting for backend to start..."
sleep 5

echo
echo "Step 4: Starting frontend..."
cd ..
npm run dev &
FRONTEND_PID=$!

echo
echo "========================================"
echo "Vedic AI Testing Environment Ready!"
echo "========================================"
echo
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
echo "Health Check: http://localhost:8000/api/health"
echo
echo "Mock database created with:"
echo "- 5 sample users"
echo "- 10 Vedic texts"
echo "- 10 sample queries and responses"
echo "- 10 feedback entries"
echo "- Training logs"
echo
echo "Use TESTING_QUESTIONNAIRE.md for comprehensive testing"
echo
echo "Press Ctrl+C to stop both servers..."

# Function to cleanup on exit
cleanup() {
    echo
    echo "Stopping servers..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set trap to cleanup on script exit
trap cleanup SIGINT SIGTERM

# Wait for user to stop
wait
