# CSMS Installation Guide

## Prerequisites

### System Requirements

- **OS**: Linux, macOS, or Windows (WSL2 recommended)
- **RAM**: Minimum 4GB, Recommended 8GB+
- **Storage**: 20GB+ available space
- **CPU**: 2+ cores

### Software Requirements

- **Node.js**: 18.x or higher
- **Python**: 3.11 or higher
- **Docker**: 20.10+ and Docker Compose 2.0+
- **Git**: 2.30+
- **PostgreSQL**: 14+ (if not using Docker)

### Optional

- **Visual Studio Code** with extensions:
  - Python
  - ESLint
  - Prettier
  - GitLens
- **Postman** for API testing
- **pgAdmin** for database management

## Installation Methods

### Method 1: Docker Compose (Recommended)

#### Step 1: Clone Repository

```bash
git clone https://github.com/wackie053093/csms.git
cd csms
```

#### Step 2: Environment Setup

```bash
# Create environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

#### Step 3: Configure Environment Variables

**Edit `.env`:**

```env
APP_NAME=CSMS
APP_ENV=development
APP_DEBUG=true
APP_URL=http://localhost:3000
```

**Edit `backend/.env`:**

```env
APP_ENV=development
DATABASE_URL=postgresql://csms:password@postgres:5432/csms
JWT_SECRET_KEY=your-secure-secret-key-min-32-chars
REDIS_URL=redis://redis:6379/0
```

**Edit `frontend/.env`:**

```env
VITE_APP_ENV=development
VITE_API_URL=http://localhost:8000
```

#### Step 4: Start Services

```bash
# Build and start all services
docker-compose up -d

# View logs
docker-compose logs -f
```

#### Step 5: Initialize Database

```bash
# Run migrations
docker-compose exec backend alembic upgrade head

# Load seed data (optional)
docker-compose exec backend python scripts/seed_data.py
```

#### Step 6: Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Database**: PostgreSQL at localhost:5432
- **Redis**: localhost:6379

### Method 2: Manual Installation (Development)

#### Backend Setup

##### Step 1: Clone and Navigate

```bash
git clone https://github.com/wackie053093/csms.git
cd csms/backend
```

##### Step 2: Create Virtual Environment

```bash
# Create venv
python -m venv venv

# Activate venv
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

##### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

##### Step 4: Setup Database

```bash
# Create PostgreSQL database
psql -U postgres -c "CREATE DATABASE csms;"
psql -U postgres -c "CREATE USER csms WITH PASSWORD 'password';"
psql -U postgres -c "ALTER ROLE csms SET client_encoding TO 'utf8';"
psql -U postgres -c "ALTER ROLE csms SET default_transaction_isolation TO 'read committed';"
psql -U postgres -c "ALTER ROLE csms SET default_transaction_deferrable TO on;"
psql -U postgres -c "ALTER ROLE csms SET default_transaction_isolation TO 'read committed';"
psql -U postgres -c "GRANT ALL PRIVILEGES ON DATABASE csms TO csms;"
```

##### Step 5: Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings
```

##### Step 6: Run Migrations

```bash
alembic upgrade head
```

##### Step 7: Start Backend

```bash
python main.py
# or
uvicorn main:app --reload
```

Backend will be available at: http://localhost:8000

#### Frontend Setup

##### Step 1: Navigate to Frontend

```bash
cd csms/frontend
```

##### Step 2: Install Dependencies

```bash
npm install
```

##### Step 3: Configure Environment

```bash
cp .env.example .env.local
# Edit with your backend URL
```

##### Step 4: Start Development Server

```bash
npm run dev
```

Frontend will be available at: http://localhost:5173

### Method 3: Production Deployment

#### Step 1: Prepare Environment

```bash
# Use production compose file
docker-compose -f docker-compose.prod.yml up -d
```

#### Step 2: Configure SSL

```bash
# Copy SSL certificates to certs/ directory
cp /path/to/cert.pem certs/
cp /path/to/key.pem certs/
```

#### Step 3: Setup Reverse Proxy

Edit `nginx.conf` with your domain and SSL settings.

#### Step 4: Initialize Database

```bash
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head
```

#### Step 5: Start Services

```bash
docker-compose -f docker-compose.prod.yml up -d
```

## Configuration

### Backend Configuration

**Key settings in `backend/.env`:**

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# Security
JWT_SECRET_KEY=your-secret-key-min-32-characters
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24

# CORS
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# Email (for notifications)
SMTP_SERVER=smtp.gmail.com
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=app-specific-password

# AI Features (optional)
OPENAI_API_KEY=sk-your-key
```

### Frontend Configuration

**Key settings in `frontend/.env`:**

```env
VITE_API_URL=http://localhost:8000
VITE_API_PREFIX=/api/v1
VITE_DEFAULT_THEME=light
VITE_ENABLE_AI_FEATURES=true
```

## Database Initialization

### Create Initial Tables

```bash
# Using Alembic
alembic upgrade head
```

### Load Sample Data

```bash
python scripts/seed_data.py
```

## First Time Usage

### Create Admin User

```bash
# Using API
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@csms.local",
    "password": "SecurePassword123!",
    "first_name": "Admin",
    "last_name": "User"
  }'
```

### Login

1. Open http://localhost:3000
2. Enter credentials
3. Click login

## Troubleshooting

### Docker Issues

#### Container won't start

```bash
# Check logs
docker-compose logs <service-name>

# Rebuild containers
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

#### Port already in use

```bash
# Change ports in docker-compose.yml or .env
# Kill process on port
lsof -i :8000  # Find process
kill -9 <PID>  # Kill it
```

### Database Issues

#### Migration fails

```bash
# Check migration status
alembic current

# Rollback and retry
alembic downgrade -1
alembic upgrade head
```

#### Connection refused

```bash
# Verify PostgreSQL is running
psql -h localhost -U postgres

# Check DATABASE_URL format
postgresql://user:password@localhost:5432/dbname
```

### Frontend Issues

#### Blank page or errors

```bash
# Clear node_modules and reinstall
rm -rf node_modules package-lock.json
npm install
npm run dev
```

#### API connection issues

```bash
# Check VITE_API_URL matches backend URL
# Check CORS settings in backend
# Verify backend is running: curl http://localhost:8000/health
```

## Verification

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Database connection
docker-compose exec backend python -c "from app.db.base import engine; engine.connect()"

# Frontend accessibility
curl http://localhost:3000 | head -20
```

## Next Steps

1. **Read User Manual**: See `docs/USER_MANUAL.md`
2. **Read Admin Manual**: See `docs/ADMIN_MANUAL.md`
3. **Configure System**: Set up programs, courses, rooms, etc.
4. **Create Users**: Add instructors and staff
5. **Schedule Classes**: Start creating schedules

## Support

For issues:
- Check logs: `docker-compose logs -f`
- Review documentation: `docs/`
- Open issue on GitHub: https://github.com/wackie053093/csms/issues
- Contact support: support@csms.local
