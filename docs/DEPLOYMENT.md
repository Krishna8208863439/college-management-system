# Deployment Guide
## AI Smart College Management Ecosystem

---

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Docker | 24+ | Container runtime |
| Docker Compose | 2.20+ | Multi-container orchestration |
| Node.js | 18+ | Frontend development |
| Python | 3.11+ | Backend development |
| PostgreSQL | 15+ | Primary database |
| MongoDB | 6+ | Chat/notifications store |
| Redis | 7+ | Caching & sessions |

---

## Option 1: Docker Compose (Recommended)

### 1. Clone & Configure

```bash
git clone https://github.com/your-org/college-management-ecosystem.git
cd college-management-ecosystem

# Copy and edit environment variables
copy backend\.env.example backend\.env
# Edit backend\.env with your actual values
```

### 2. Start All Services

```bash
# Build and start everything
docker-compose up --build -d

# View logs
docker-compose logs -f backend

# Check service health
docker-compose ps
```

### 3. Run Database Migrations & Seed

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Seed demo data
docker-compose exec backend python -m scripts.seed_data
```

### 4. Access the Application

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/api/docs |
| Nginx Proxy | http://localhost:80 |

### 5. Demo Credentials

| Role | Email | Password |
|------|-------|---------|
| Admin | admin@college.edu | Admin@123 |
| Teacher | teacher01@college.edu | Teacher@123 |
| Student | student01@college.edu | Student@123 |

---

## Option 2: Local Development Setup

### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
copy .env.example .env
# Edit .env with local DB credentials

# Run database migrations
alembic upgrade head

# Seed demo data
python -m scripts.seed_data

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
# Opens at http://localhost:5173
```

### Database Setup (Local)

```sql
-- PostgreSQL
CREATE DATABASE college_erp;
CREATE USER college_user WITH PASSWORD 'college_pass';
GRANT ALL PRIVILEGES ON DATABASE college_erp TO college_user;
```

---

## Option 3: Production Deployment (AWS/Azure)

### Environment Variables for Production

Edit `backend/.env`:

```env
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<generate-256-bit-random-key>
DATABASE_URL=postgresql+asyncpg://user:pass@rds-endpoint:5432/college_erp
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net
REDIS_URL=redis://elasticache-endpoint:6379/0
USE_S3=true
AWS_ACCESS_KEY_ID=<key>
AWS_SECRET_ACCESS_KEY=<secret>
AWS_S3_BUCKET=college-uploads
ALLOWED_ORIGINS=https://yourdomain.com
```

### Generate Production Secret Key

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Docker Production Build

```bash
# Build production images
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Scale backend workers
docker-compose up -d --scale backend=3
```

### SSL/HTTPS Setup (Let's Encrypt)

```bash
# Install certbot
apt install certbot python3-certbot-nginx

# Generate certificate
certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
certbot renew --dry-run
```

---

## AI Model Setup

### Face Recognition (InsightFace)

```bash
# Models download automatically on first run
# Requires internet access during first startup
# Models stored in: backend/ai_models/face/

# GPU setup (optional, for faster recognition)
pip install onnxruntime-gpu
# Edit .env: FACE_MODELS_DIR=ai_models/face
```

### LLM Chatbot (Ollama)

```bash
# Install Ollama
# Windows: https://ollama.ai/download

# Pull LLaMA 3 model (4GB download)
ollama pull llama3

# Start Ollama service
ollama serve

# Verify
curl http://localhost:11434/api/tags
```

### Pre-train ML Models

```bash
cd backend
python -c "
from app.ai.prediction.performance_predictor import predictor
df = predictor._generate_synthetic_data(2000)
metrics = predictor.train(df)
print('Training complete:', metrics)
"
```

---

## Running Tests

```bash
cd backend

# Install test dependencies
pip install pytest pytest-asyncio httpx aiosqlite pillow

# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage
pytest --cov=app --cov-report=html
```

---

## Monitoring & Maintenance

### View Logs

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# Specific lines
docker-compose logs --tail=100 backend
```

### Database Backup

```bash
# PostgreSQL backup
docker-compose exec postgres pg_dump -U college_user college_erp > backup.sql

# MongoDB backup
docker-compose exec mongodb mongodump --out /backup

# Restore PostgreSQL
docker-compose exec -T postgres psql -U college_user college_erp < backup.sql
```

### Update Application

```bash
git pull origin main
docker-compose build backend frontend
docker-compose up -d
docker-compose exec backend alembic upgrade head
```

### Performance Tuning

```bash
# Increase backend workers (production)
# In docker-compose.yml:
# CMD ["uvicorn", "app.main:app", "--workers", "8", ...]

# PostgreSQL connection pool
# In .env: DATABASE_URL=...?pool_size=20&max_overflow=40

# Redis memory limit
# In docker-compose.yml: command: redis-server --maxmemory 512mb
```

---

## Troubleshooting

| Issue | Solution |
|-------|---------|
| `Connection refused: PostgreSQL` | Check `DATABASE_URL` in `.env` |
| `Face recognition slow` | Install `onnxruntime-gpu` for GPU support |
| `Chatbot not responding` | Verify Ollama is running: `ollama serve` |
| `JWT expired error` | Check `ACCESS_TOKEN_EXPIRE_MINUTES` in `.env` |
| `CORS error in browser` | Add frontend URL to `ALLOWED_ORIGINS` |
| `File upload 413 error` | Increase `client_max_body_size` in nginx.conf |
| `Celery tasks not running` | Start worker: `celery -A app.celery worker -l info` |

---

## Directory Structure Reference

```
college-management-ecosystem/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI app entry point
│   │   ├── core/                # Config, DB, security, deps
│   │   ├── models/              # SQLAlchemy ORM models
│   │   ├── api/v1/              # Route handlers
│   │   ├── services/            # Business logic layer
│   │   └── ai/                  # AI modules
│   │       ├── face_recognition/
│   │       ├── prediction/
│   │       └── chatbot/
│   ├── alembic/                 # DB migrations
│   ├── scripts/                 # Utility scripts
│   ├── tests/                   # Test suite
│   ├── ai_models/               # Trained model files
│   ├── uploads/                 # Uploaded files
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── pages/               # React pages per role
│   │   ├── components/          # Reusable components
│   │   ├── services/            # API client layer
│   │   ├── context/             # React context (Auth)
│   │   └── types/               # TypeScript types
│   ├── package.json
│   └── Dockerfile
├── nginx/                       # Nginx reverse proxy config
├── docs/                        # All documentation
├── docker-compose.yml
└── README.md
```
