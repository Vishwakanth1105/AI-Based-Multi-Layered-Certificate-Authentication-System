# CredBuddy Project Structure

Complete overview of the project architecture and file organization.

## Directory Structure

```
credBuddy/
├── backend/                        # Python FastAPI backend
│   ├── app/                       # Application package (single entry point)
│   │   ├── main.py                # FastAPI app: CORS, lifespan, health, routers
│   │   ├── core/
│   │   │   ├── config.py          # pydantic-settings (env-driven, JWT secret required)
│   │   │   ├── security.py        # JWT + Argon2 password hashing
│   │   │   └── types.py           # GUID SQLAlchemy type (defined once)
│   │   ├── api/
│   │   │   ├── deps.py            # Auth dependencies (current user / admin / verified)
│   │   │   ├── auth.py            # Register, login, me, logout
│   │   │   ├── certificates.py    # Upload, list, get, delete
│   │   │   ├── verify.py          # Verification endpoint + AI status
│   │   │   ├── reports.py         # Report retrieval (owner or admin)
│   │   │   └── admin.py           # Users, logs, stats (admin only)
│   │   ├── db/
│   │   │   ├── session.py         # Engine, SessionLocal, get_db
│   │   │   └── base.py            # Base + model registry for create_all
│   │   ├── models/                # user, certificate, report, audit_log
│   │   ├── schemas/               # Pydantic request/response models
│   │   ├── services/
│   │   │   └── verification.py    # Orchestrates the AI engine; degrades gracefully
│   │   └── ai_engine/
│   │       ├── ocr_extractor.py       # Tesseract OCR + field parsing
│   │       ├── train_model.py         # Classifier (model file or rule-based fallback)
│   │       ├── verify_certificate.py  # Multi-layer verification pipeline
│   │       └── explain_results.py     # Template-based explanations
│   │
│   ├── scripts/
│   │   ├── create_admin.py        # Interactive admin provisioning (no hardcoded creds)
│   │   └── check_env.py           # Verify Tesseract/Poppler availability
│   │
│   ├── tests/                     # pytest suite (auth security, uploads, health)
│   ├── uploads/                   # Runtime storage of uploaded files (gitignored)
│   ├── requirements.txt           # Core dependencies
│   ├── requirements-ai.txt        # Optional OCR/ML stack
│   ├── requirements-dev.txt       # Test tooling
│   └── Dockerfile                 # Production container
│
├── frontend/                      # React 18 + Vite frontend
│   ├── src/
│   │   ├── components/            # Navbar, UploadCard, CertificateCard, StatCard,
│   │   │                          # Alert, Loading, ProtectedRoute
│   │   ├── context/AuthContext.jsx
│   │   ├── pages/                 # Landing, Login, Register, Dashboard,
│   │   │                          # Reports, ReportDetail, Admin
│   │   ├── services/api.js        # Axios instance + interceptors + endpoint wrappers
│   │   ├── App.jsx                # Routing with role guards
│   │   └── main.jsx
│   ├── .eslintrc.cjs              # ESLint configuration (npm run lint)
│   ├── nginx.conf                 # Prod web server (/api -> backend:8000)
│   ├── vite.config.js             # Dev server: port 5173, proxy /api -> :8000
│   └── Dockerfile
│
├── supabase/
│   ├── init.sql                   # Schema ONLY - no seed users
│   └── config.json
│
├── docs/                          # API.md, DEPLOYMENT.md, QUICKSTART.md
├── .github/workflows/ci-cd.yml    # Backend tests, frontend lint/build, docker build
├── .env.example                   # Template (JWT_SECRET_KEY must be replaced)
├── setup.sh / setup.bat           # One-command setup (Linux/macOS vs Windows)
├── start-all.bat                  # Launch backend + frontend dev servers
└── docker-compose.yml             # postgres + backend + frontend
```

## Key Design Decisions

- **Single entry point**: `uvicorn app.main:app` everywhere (dev, Docker, CI).
  Environment variables control behavior; there is no separate dev launcher.
- **Optional AI stack**: core API runs without `requirements-ai.txt`. When the
  stack is missing, `/verify/` returns HTTP 503 with install instructions and
  `/verify/status` reports availability.
- **No seeded users**: databases start empty. First admin comes from
  `python -m scripts.create_admin`; recruiters self-register. Registration is
  always role=recruiter server-side.
- **Shared GUID type**: defined once in `app/core/types.py`, used by all models.
- **Secrets**: `JWT_SECRET_KEY` has no default/fallback - misconfiguration fails
  fast at startup instead of silently using a weak key.

## Data Flow

### Certificate Verification Flow

```
1. User uploads certificate (PDF/image) -> POST /certificates/upload
2. File stored under a random UUID name in backend/uploads/
3. User clicks "Verify" -> POST /verify/
4. services/verification.py runs:
   a. OCR extraction (Tesseract)
   b. Classification (model or rule-based fallback)
   c. Visual + contextual heuristics
   d. Weighted score -> Authentic | Suspicious | Tampered
   e. Template-based explanation
5. Report persisted (1:1 with certificate), certificate status updated
6. Frontend displays the detailed report
```

### Authentication Flow

```
1. POST /auth/login with email + password
2. Server verifies Argon2 hash (generic error on failure - no user enumeration)
3. JWT issued ({sub, role, exp})
4. Frontend stores token; axios interceptor attaches Authorization header
5. Role-gated routes enforced by dependencies (deps.py)
```

## API Endpoint Summary

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/auth/register` | Register recruiter account | No |
| POST | `/auth/login` | Authenticate | No |
| GET | `/auth/me` | Current user | JWT |
| POST | `/auth/logout` | Logout (audit-logged) | JWT |
| POST | `/certificates/upload` | Upload certificate | Verified |
| GET | `/certificates/` | List own certificates | Verified |
| DELETE | `/certificates/{id}` | Delete own certificate | Verified |
| POST | `/verify/` | Run verification | Verified |
| GET | `/verify/status` | AI stack availability | No |
| GET | `/reports/` | Own reports | Verified |
| GET | `/reports/certificate/{cid}` | Report for certificate | Owner/Admin |
| GET | `/admin/users` | List users | Admin |
| PATCH | `/admin/users/{id}/verify` | Mark verified | Admin |
| DELETE | `/admin/users/{id}` | Delete user | Admin |
| GET | `/admin/stats` | Dashboard stats | Admin |
| GET | `/admin/logs` | Audit logs | Admin |

## Security Model

- Argon2 password hashing; login always verifies passwords
- Roles are server-assigned: registration forces `recruiter`; admins are
  provisioned out-of-band via script
- Ownership checks on every certificate/report access
- CORS restricted to `FRONTEND_URL`; explicit method/header allowlist
- Generic auth errors prevent user enumeration
- Internal server paths are never returned in API responses
- Global exception handler returns no internals

## Development Workflow

```bash
setup.bat            # or bash setup.sh on Linux/macOS
start-all.bat        # backend + frontend
cd backend && pytest # run tests
```
