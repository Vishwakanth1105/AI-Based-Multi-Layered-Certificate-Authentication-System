#!/bin/bash

# CredBuddy Setup Script for Linux/macOS

echo "======================================"
echo "  CredBuddy Setup Script"
echo "======================================"
echo ""

# Check prerequisites
echo "Checking prerequisites..."

if ! command -v python3 &> /dev/null; then
    echo "[!] Python 3 is not installed. Please install Python 3.11 or higher."
    exit 1
fi
echo "[ok] Python found: $(python3 --version)"

if ! command -v node &> /dev/null; then
    echo "[!] Node.js is not installed. Please install Node.js 18 or higher."
    exit 1
fi
echo "[ok] Node.js found: $(node --version)"

if ! command -v tesseract &> /dev/null; then
    echo "[i] Tesseract OCR not found (optional - needed only for the AI verification stack)."
fi

echo ""
echo "Setting up CredBuddy..."
echo ""

# Create .env file
if [ ! -f .env ]; then
    cp .env.example .env
    echo "[i] .env created from .env.example - EDIT IT and set JWT_SECRET_KEY before first run."
else
    echo "[i] .env already exists - keeping it."
fi

# Backend setup
echo ""
echo "Setting up backend..."
cd backend

if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

source venv/bin/activate
pip install --upgrade pip
pip install -r requirements-dev.txt || { echo "[!] Backend dependency installation failed."; cd ..; exit 1; }
cd ..

# Frontend setup
echo ""
echo "Setting up frontend..."
cd frontend
npm install || { echo "[!] Frontend dependency installation failed."; cd ..; exit 1; }
cd ..

echo ""
echo "======================================"
echo "  Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit .env and set a strong JWT_SECRET_KEY"
echo ""
echo "2. Create your admin account:"
echo "   cd backend && source venv/bin/activate"
echo "   python -m scripts.create_admin"
echo ""
echo "3. Start backend + frontend:"
echo "   uvicorn app.main:app --reload   (from backend/, venv active)"
echo "   npm run dev                     (from frontend/)"
echo ""
echo "Optional AI/OCR stack for verification:"
echo "   pip install -r requirements-ai.txt  (+ Tesseract OCR and Poppler)"
echo "   Check readiness: python -m scripts.check_env"
echo ""
echo "Or use Docker:"
echo "   docker-compose up -d"
echo ""
echo "Access the application at:"
echo "  Frontend: http://localhost:5173"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
