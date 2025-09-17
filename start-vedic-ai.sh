#!/bin/bash

echo "Starting Vedic AI Full Stack Application..."
echo

# Check if Python backend is available
if [ ! -f "backend/main.py" ]; then
    echo "ERROR: Backend not found. Please ensure the backend directory exists."
    exit 1
fi

# Start Python backend server
echo "Starting Python backend server..."
cd backend
python main.py &
BACKEND_PID=$!
cd ..

# Wait for backend to start
echo "Waiting for backend to start..."
sleep 5

# Check if frontend exists
if [ ! -f "package.json" ]; then
    echo "ERROR: Frontend not found. Please ensure you're in the correct directory."
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Start React frontend
echo "Starting React frontend..."
npm run dev &
FRONTEND_PID=$!

echo
echo "Vedic AI is starting up..."
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo "API Docs: http://localhost:8000/docs"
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
