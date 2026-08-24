# Deployment Guide

This guide covers deploying CredBuddy to various platforms.

## Table of Contents
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
  - [Frontend (Vercel)](#frontend-vercel)
  - [Backend (Render)](#backend-render)
  - [Database (Supabase)](#database-supabase)

---

## Local Development

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Tesseract OCR

### Quick Start

1. **Clone and setup**:
```bash
git clone <repository-url>
cd credBuddy
cp .env.example .env
```

2. **Start Database**:
```bash
# Using Docker
docker run -d \
  --name credbuddy-db \
  -e POSTGRES_DB=credbuddy \
  -e POSTGRES_USER=postgres \
  -e POSTGRES_PASSWORD=postgres \
  -p 5432:5432 \
  postgres:15
```

3. **Initialize Database**:
```bash
psql -U postgres -d credbuddy -f supabase/init.sql
```

4. **Start Backend**:
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

5. **Start Frontend**:
```bash
cd frontend
npm install
npm run dev
```

---

## Docker Deployment

### Using Docker Compose

1. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

2. **Build and run**:
```bash
docker-compose up -d
```

3. **View logs**:
```bash
docker-compose logs -f
```

4. **Stop services**:
```bash
docker-compose down
```

### Individual Container Deployment

**Backend**:
```bash
cd backend
docker build -t credbuddy-backend .
docker run -d \
  --name credbuddy-backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  credbuddy-backend
```

**Frontend**:
```bash
cd frontend
docker build -t credbuddy-frontend .
docker run -d \
  --name credbuddy-frontend \
  -p 5173:5173 \
  credbuddy-frontend
```

---

## Cloud Deployment

### Frontend (Vercel)

1. **Install Vercel CLI**:
```bash
npm install -g vercel
```

2. **Deploy**:
```bash
cd frontend
vercel --prod
```

3. **Environment Variables**:
Set in Vercel dashboard:
- `VITE_API_URL`: Your backend URL
- `VITE_SUPABASE_URL`: Your Supabase project URL
- `VITE_SUPABASE_ANON_KEY`: Your Supabase anon key

### Backend (Render)

1. **Create `render.yaml`** (already included in project)

2. **Connect GitHub repo** to Render

3. **Set Environment Variables** in Render dashboard:
```
DATABASE_URL=postgresql://...
JWT_SECRET_KEY=your-secret-key
SUPABASE_URL=https://...
SUPABASE_KEY=your-key
OPENAI_API_KEY=sk-...
```

4. **Deploy**: Render will auto-deploy from main branch

### Alternative: Heroku

```bash
# Login
heroku login

# Create app
heroku create credbuddy-api

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set JWT_SECRET_KEY=your-secret

# Deploy
git push heroku main
```

### Database (Supabase)

1. **Create Project** at [supabase.com](https://supabase.com)

2. **Run initialization SQL**:
   - Copy contents of `supabase/init.sql`
   - Paste into Supabase SQL Editor
   - Execute

3. **Get credentials**:
   - Project URL: Settings → API
   - Anon Key: Settings → API
   - Service Role Key: Settings → API

4. **Update `.env`**:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key
DATABASE_URL=postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres
```

### Alternative: AWS RDS

1. **Create PostgreSQL RDS instance**
2. **Configure security groups** for access
3. **Run initialization SQL**
4. **Update DATABASE_URL** in environment

---

## Production Checklist

- [ ] Change all default passwords
- [ ] Generate secure JWT secret key
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set up backup strategy
- [ ] Configure logging and monitoring
- [ ] Enable rate limiting
- [ ] Set up error tracking (Sentry)
- [ ] Configure CDN for static assets
- [ ] Test all endpoints
- [ ] Run security audit
- [ ] Document API version

---

## Environment Variables Reference

### Required
- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET_KEY`: Secret for JWT signing
- `SUPABASE_URL`: Supabase project URL
- `SUPABASE_KEY`: Supabase anon key

### Optional
- `OPENAI_API_KEY`: For enhanced AI explanations
- `FRONTEND_URL`: For CORS configuration
- `BACKEND_PORT`: Backend server port (default: 8000)
- `TESSERACT_PATH`: Custom Tesseract installation path

---

## Monitoring & Maintenance

### Health Checks

**Backend**:
```bash
curl http://your-api-url/health
```

**Frontend**:
Check if homepage loads correctly

### Logs

**Docker**:
```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

**Render**: View logs in dashboard

**Vercel**: View logs in dashboard

### Database Backups

**Supabase**: Automatic daily backups (Pro plan)

**Manual backup**:
```bash
pg_dump -h localhost -U postgres credbuddy > backup.sql
```

### Updates

```bash
# Pull latest changes
git pull origin main

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

---

## Scaling

### Horizontal Scaling
- Use load balancer (e.g., Nginx, AWS ALB)
- Deploy multiple backend instances
- Use Redis for session management

### Database Scaling
- Enable read replicas
- Implement connection pooling (PgBouncer)
- Consider sharding for large datasets

### Caching
- Implement Redis for API responses
- Use CDN for static frontend assets
- Cache ML model predictions

---

## Troubleshooting

### Backend won't start
- Check DATABASE_URL is correct
- Verify all dependencies installed
- Check PostgreSQL is running
- Review logs for errors

### Frontend can't connect to backend
- Verify VITE_API_URL is correct
- Check CORS configuration
- Ensure backend is running
- Check network/firewall

### Certificate verification fails
- Ensure Tesseract is installed
- Check file permissions
- Verify upload folder exists
- Check file size limits

---

## Support

For deployment issues, contact: support@credbuddy.com
