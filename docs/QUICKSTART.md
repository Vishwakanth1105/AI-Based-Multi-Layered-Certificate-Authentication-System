# CredBuddy Quickstart Guide

Get CredBuddy running in 5 minutes!

## Option 1: Docker (Recommended)

```bash
# 1. Clone and navigate
git clone <repository-url>
cd credBuddy

# 2. Configure environment
cp .env.example .env
# Edit .env with your settings

# 3. Start everything
docker-compose up -d

# 4. Access application
# Frontend: http://localhost:5173
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**Create the first admin account:**
```bash
cd backend
python -m scripts.create_admin
```
Recruiter accounts self-register from the web UI. No default credentials ship with the app.

## Option 2: Manual Setup

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Tesseract OCR

### Steps

**1. Database Setup**
```bash
# Create database
createdb credbuddy

# Initialize schema
psql -d credbuddy -f supabase/init.sql
```

**2. Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env in project root
cp ../.env.example ../.env

# Start backend
uvicorn app.main:app --reload
```

**3. Frontend Setup** (New Terminal)
```bash
cd frontend
npm install
npm run dev
```

**4. Access Application**
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000

## Quick Test

1. **Register** a recruiter account from the web UI (or create an admin via `python -m scripts.create_admin`)
2. **Upload** a certificate (PDF/JPG/PNG)
3. **Click "Verify Now"** to run AI verification (requires the optional AI stack)
4. **View Report** with detailed analysis

## Common Issues

**Backend won't start:**
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Ensure Tesseract is installed

**Frontend can't connect:**
- Verify backend is running on port 8000
- Check VITE_API_URL in frontend/.env

**Database error:**
- Run initialization SQL: `psql -d credbuddy -f supabase/init.sql`

## Next Steps

- Read [API Documentation](docs/API.md)
- Check [Deployment Guide](docs/DEPLOYMENT.md)
- Review [Full README](README.md)

## Support

Issues? Create an issue on GitHub or contact support@credbuddy.com
