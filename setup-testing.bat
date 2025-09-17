@echo off
echo Setting up Vedic AI for testing...
echo.

echo Step 1: Creating mock database...
cd backend
python scripts/create_mock_database.py
if %errorlevel% neq 0 (
    echo ERROR: Failed to create mock database
    pause
    exit /b 1
)

echo.
echo Step 2: Starting backend server...
start "Vedic AI Backend" cmd /k "python main.py"

echo.
echo Step 3: Waiting for backend to start...
timeout /t 5 /nobreak > nul

echo.
echo Step 4: Starting frontend...
cd ..
start "Vedic AI Frontend" cmd /k "npm run dev"

echo.
echo ========================================
echo Vedic AI Testing Environment Ready!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo Health Check: http://localhost:8000/api/health
echo.
echo Mock database created with:
echo - 5 sample users
echo - 10 Vedic texts
echo - 10 sample queries and responses
echo - 10 feedback entries
echo - Training logs
echo.
echo Use TESTING_QUESTIONNAIRE.md for comprehensive testing
echo.
echo Press any key to exit...
pause > nul
