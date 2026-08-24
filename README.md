# CREDBUDDY - AI-Based Multi-Layer Certificate Verification System

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![React](https://img.shields.io/badge/react-18.2+-blue.svg)](https://reactjs.org/)
[![FastAPI](https://img.shields.io/badge/fastapi-0.104+-green.svg)](https://fastapi.tiangolo.com/)

An intelligent, full-stack web application that automates certificate verification for recruiters using AI, OCR, and machine learning to detect forgery and tampering.

## 🚀 Features

- **AI-Powered Verification**: Random Forest classifier trained to detect certificate anomalies
- **OCR Extraction**: Tesseract-based text extraction from PDFs and images
- **Multi-Layer Analysis**: Visual, contextual, and ML-based tampering detection
- **Explainable Results**: Human-readable verification reports with confidence scores
- **Role-Based Access**: Admin and Recruiter roles with JWT authentication
- **Real-Time Processing**: Instant verification with detailed confidence scores
- **Audit Logging**: Complete activity tracking for compliance
- **Modern UI**: React + Tailwind CSS responsive interface

## 📋 Table of Contents

- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Quick Start](#quick-start)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## 🛠 Technology Stack

### Backend
- **Framework**: FastAPI (Python 3.11+)
- **Database**: PostgreSQL / SQLite dev fallback (SQLAlchemy ORM)
- **AI/ML**: Scikit-learn + Tesseract OCR (optional stack)
- **Explanations**: Template-based generator
- **Authentication**: JWT (python-jose) + Argon2 password hashing

### Frontend
- **Framework**: React 18 with Vite
- **Styling**: Tailwind CSS
- **Routing**: React Router v6
- **HTTP Client**: Axios
- **Icons**: Lucide React

### DevOps
- **Containerization**: Docker + Docker Compose
- **CI/CD**: GitHub Actions
- **Deployment**: Vercel/Netlify (Frontend), Render/Heroku (Backend)

## 🏗 System Architecture

```
┌─────────────────┐
│  React Frontend │
│   (Vite + TW)   │
└────────┬────────┘
         │
         │ REST API
         │
┌────────▼────────┐         ┌──────────────┐
│  FastAPI Backend├────────►│  PostgreSQL  │
│                 │         │  (Supabase)  │
└────────┬────────┘         └──────────────┘
         │
    ┌────┴────┐
    │         │
┌───▼──┐  ┌──▼───┐
│ OCR  │  │  ML  │
│Engine│  │Model │
└──────┘  └──────┘
```

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Tesseract OCR
- Docker (optional)

### One-Command Setup with Docker

```bash
# Clone the repository
git clone https://github.com/yourusername/credbuddy.git
cd credbuddy

# Copy environment variables
cp .env.example .env

# Edit .env with your configuration
nano .env

# Start all services
docker-compose up -d
```

Access the application:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 📦 Installation

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies (use requirements-dev.txt to include test tooling)
pip install -r requirements.txt

# Set up environment variables
cp ../.env.example ../.env
# Edit .env and set a strong JWT_SECRET_KEY - the app refuses to start without it.

# Initialize database
# Run the SQL script in supabase/init.sql on your PostgreSQL instance
# (SQLite is used automatically in development if no DATABASE_URL is set)

# Start the backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### First Admin Account

No default credentials ship with the app. After starting the backend:

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python -m scripts.create_admin
```

Recruiter accounts self-register from the web UI.

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Backend
BACKEND_PORT=8000
DATABASE_URL=sqlite:///./credbuddy.db

# JWT (REQUIRED - generate with: python -c "import secrets; print(secrets.token_urlsafe(48))")
JWT_SECRET_KEY=<long-random-string>
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
FRONTEND_URL=http://localhost:5173

# Frontend (frontend/.env)
VITE_API_URL=/api
```

### Database Initialization

```bash
# Connect to PostgreSQL
psql -U postgres -d credbuddy

# Run initialization script
\i supabase/init.sql
```

## 🎯 Usage

### Accounts

There are **no default credentials**. The first admin is created with:

```bash
cd backend
python -m scripts.create_admin
```

Recruiter accounts register themselves from the web UI.

### Basic Workflow

1. **Register/Login**: Create an account or sign in
2. **Upload Certificate**: Drag-and-drop PDF or image (max 10MB)
3. **Verify**: Click "Verify Now" to run AI analysis
4. **View Report**: Get detailed verification report with confidence score
5. **Take Action**: Accept or reject based on AI recommendation

### API Usage

```bash
# Register new user
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "password": "SecurePass123"
  }'

# Login
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePass123"
  }'

# Upload certificate
curl -X POST http://localhost:8000/certificates/upload \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@certificate.pdf"

# Verify certificate
curl -X POST http://localhost:8000/verify/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"certificate_id": "CERT_UUID"}'
```

## 📚 API Documentation

Full API documentation available at: `http://localhost:8000/docs`

### Key Endpoints

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register new user | No |
| POST | `/auth/login` | Authenticate user | No |
| GET | `/auth/me` | Get current user | Yes |
| POST | `/certificates/upload` | Upload certificate | Yes |
| GET | `/certificates/` | List certificates | Yes |
| POST | `/verify/` | Verify certificate | Yes |
| GET | `/reports/{id}` | Get verification report | Yes |
| GET | `/admin/users` | List all users | Admin |
| GET | `/admin/stats` | System statistics | Admin |

## 🚢 Deployment

### Docker Deployment

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment

**Frontend (Vercel)**:
```bash
cd frontend
vercel --prod
```

**Backend (Render/Heroku)**:
```bash
cd backend
# Follow platform-specific deployment guides
```

### Environment Variables for Production

Ensure all sensitive variables are set in your deployment platform's environment settings.

## 🧪 Testing

```bash
# Backend tests
cd backend
pip install -r requirements-dev.txt
pytest

# Frontend lint + build
cd frontend
npm run lint
npm run build
```

## 📊 Database Schema

```sql
users (user_id, name, email, password_hash, role, verified, created_at)
certificates (certificate_id, user_id, file_path, status, upload_date)
verification_reports (report_id, certificate_id, result, explanation, confidence_score)
audit_logs (log_id, user_id, action, timestamp, ip_address)
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Tesseract OCR for text extraction
- Scikit-learn for ML capabilities (optional AI stack)
- FastAPI for modern Python backend
- React team for the amazing frontend library

## 📧 Support

For support, email support@credbuddy.com or create an issue in this repository.

---

**Built with ❤️ by the CredBuddy Team**
