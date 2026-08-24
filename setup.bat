@echo off
REM CredBuddy Windows setup script
setlocal enabledelayedexpansion

echo ========================================
echo   CredBuddy Setup (Windows)
echo ========================================

where python >nul 2>nul
if errorlevel 1 (
    echo [!] Python not found. Install Python 3.11+ first.
    exit /b 1
)

where node >nul 2>nul
if errorlevel 1 (
    echo [!] Node.js not found. Install Node 18+ first.
    exit /b 1
)

REM Environment file
if not exist ".env" (
    copy .env.example .env >nul
    echo [i] Created .env from .env.example - EDIT IT and set JWT_SECRET_KEY before first run.
) else (
    echo [i] .env already exists - keeping it.
)

REM Backend venv + deps
echo [..] Setting up backend...
cd backend
if not exist "venv" python -m venv venv
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
if errorlevel 1 (
    echo [!] Backend dependency installation failed.
    cd ..
    exit /b 1
)
cd ..

REM Frontend deps
echo [..] Setting up frontend...
cd frontend
call npm install
if errorlevel 1 (
    echo [!] Frontend dependency installation failed.
    cd ..
    exit /b 1
)
cd ..

echo.
echo ========================================
echo   Setup complete!
echo ========================================
echo.
echo Next steps:
echo   1. Edit .env and set a strong JWT_SECRET_KEY
echo   2. start-all.bat            ^(run backend + frontend^)
echo   3. Create your admin user:
echo        cd backend ^&^& venv\Scripts\activate ^&^& python -m scripts.create_admin
echo   4. Register recruiter accounts from the web UI
echo.
echo Optional AI/OCR stack for verification:
echo        pip install -r backend\requirements-ai.txt  (+ Tesseract OCR and Poppler)
echo        Check readiness:  cd backend ^&^& python -m scripts.check_env
