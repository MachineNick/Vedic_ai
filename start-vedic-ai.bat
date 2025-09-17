@echo off
echo Starting Vedic AI Full Stack Application...
echo.

echo Checking if Python backend is available...
cd backend
if not exist "main.py" (
    echo ERROR: Backend not found. Please ensure the backend directory exists.
    pause
    exit /b 1
)

echo Starting Python backend server...
start "Vedic AI Backend" cmd /k "python main.py"

echo Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo Starting React frontend...
cd ..
if not exist "package.json" (
    echo ERROR: Frontend not found. Please ensure you're in the correct directory.
    pause
    exit /b 1
)

echo Starting frontend development server...
start "Vedic AI Frontend" cmd /k "npm run dev"

echo.
echo Vedic AI is starting up...
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit...
pause > nul
