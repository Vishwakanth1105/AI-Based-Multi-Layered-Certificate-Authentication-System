@echo off
echo ========================================
echo   Starting CredBuddy Application
echo ========================================
echo.
echo Backend will start on: http://localhost:8000
echo Frontend will start on: http://localhost:5173
echo.

REM Sanity check: backend virtual environment
if not exist "backend\venv\Scripts\activate.bat" (
    echo [!] Backend venv not found. Run setup.bat first.
    pause
    exit /b 1
)

if not exist "backend\.env" (
    if exist ".env" (
        copy .env backend\.env >nul
        echo [i] Copied root .env to backend\.env
    ) else (
        echo [!] No .env found. Copy .env.example to .env and set JWT_SECRET_KEY.
        pause
        exit /b 1
    )
)

REM Start backend in new window (single entry point)
start "CredBuddy Backend" cmd /k "cd backend && venv\Scripts\activate && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"

REM Wait 3 seconds
timeout /t 3 /nobreak >nul

REM Start frontend in new window
start "CredBuddy Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ========================================
echo   CredBuddy Started!
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo API Docs: http://localhost:8000/docs
echo.
echo Press any key to exit this window...
pause >nul
