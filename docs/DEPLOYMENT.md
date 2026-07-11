# CSMS Development Deployment Guide

## Development Setup

### Quick Start (Docker)

```bash
# Clone repository
git clone https://github.com/wackie053093/csms.git
cd csms

# Create environment files
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start services
docker-compose up -d

# Initialize database
docker-compose exec backend alembic upgrade head

# Access application
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## GitHub Actions CI/CD Pipeline

### Workflows

The project includes automated CI/CD workflows:

#### 1. Backend Tests

**File:** `.github/workflows/backend-tests.yml`

Runs on every push and pull request:
- Linting with flake8
- Type checking with mypy
- Unit tests with pytest
- Code coverage report

```yaml
name: Backend Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r backend/requirements.txt
      - run: flake8 backend/app
      - run: mypy backend/app
      - run: pytest backend/tests
      - uses: codecov/codecov-action@v3
```

#### 2. Frontend Tests

**File:** `.github/workflows/frontend-tests.yml`

Runs on every push and pull request:
- ESLint linting
- Prettier formatting check
- Unit tests with Jest
- Component tests
- Code coverage

```yaml
name: Frontend Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: cd frontend && npm install
      - run: npm run lint
      - run: npm run format:check
      - run: npm run test:coverage
      - uses: codecov/codecov-action@v3
```

#### 3. Build & Deploy

**File:** `.github/workflows/deploy.yml`

Triggered on release:
- Build Docker images
- Push to registry
- Deploy to production

```yaml
name: Build & Deploy
on:
  release:
    types: [published]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: docker/setup-buildx-action@v2
      - run: docker-compose -f docker-compose.prod.yml build
      - run: docker-compose -f docker-compose.prod.yml up -d
```

## Production Deployment

### Prerequisites

- Linux server (Ubuntu 20.04+)
- Docker & Docker Compose
- PostgreSQL 14+
- Redis
- Nginx
- SSL certificate

### Deployment Steps

#### 1. Prepare Server

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create app directory
sudo mkdir -p /opt/csms
sudo chown $USER:$USER /opt/csms
```

#### 2. Clone & Configure

```bash
cd /opt/csms
git clone https://github.com/wackie053093/csms.git .

# Create production env file
cp .env.production .env
cp backend/.env.production backend/.env
cp frontend/.env.production frontend/.env

# Edit environment files with production values
nano .env
nano backend/.env
nano frontend/.env
```

#### 3. SSL Configuration

```bash
# Create SSL directory
sudo mkdir -p /opt/csms/certs

# Copy certificates
sudo cp /path/to/cert.pem /opt/csms/certs/
sudo cp /path/to/key.pem /opt/csms/certs/
sudo chmod 600 /opt/csms/certs/key.pem
```

#### 4. Start Services

```bash
# Use production compose file
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose -f docker-compose.prod.yml exec backend alembic upgrade head

# Load initial data
docker-compose -f docker-compose.prod.yml exec backend python scripts/seed_data.py
```

#### 5. Nginx Reverse Proxy

**File:** `/etc/nginx/sites-available/csms`

```nginx
upstream backend {
    server localhost:8000;
}

upstream frontend {
    server localhost:3000;
}

server {
    listen 80;
    server_name csms.local;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name csms.local;

    ssl_certificate /opt/csms/certs/cert.pem;
    ssl_certificate_key /opt/csms/certs/key.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location /api {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/csms /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 6. Monitoring & Logs

```bash
# View logs
docker-compose -f docker-compose.prod.yml logs -f

# View specific service logs
docker-compose -f docker-compose.prod.yml logs -f backend
docker-compose -f docker-compose.prod.yml logs -f frontend

# Check service health
curl https://csms.local/api/health
```

## Continuous Integration

### Running Tests Locally

#### Backend

```bash
cd backend

# Install dev dependencies
pip install -r requirements-dev.txt

# Run tests
pytest tests/ -v

# Generate coverage
pytest tests/ --cov=app --cov-report=html

# Run linting
flake8 app/
mypy app/
black app/ --check
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run tests
npm test

# Generate coverage
npm run test:coverage

# Lint
npm run lint

# Format check
npm run format:check
```

## Database Migrations

### Creating Migrations

```bash
# Auto-generate migration
alembic revision --autogenerate -m "Add new table"

# Review generated migration
nano alembic/versions/new_migration.py

# Apply migration
alembic upgrade head
```

## Backup & Recovery

### Automated Backups

**File:** `/opt/csms/backup.sh`

```bash
#!/bin/bash
BACKUP_DIR="/opt/csms/backups"
DATE=$(date +"%Y%m%d_%H%M%S")

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
docker-compose exec -T postgres pg_dump -U csms csms | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Backup files
tar -czf $BACKUP_DIR/files_$DATE.tar.gz /opt/csms

# Keep only last 7 days
find $BACKUP_DIR -mtime +7 -delete
```

Schedule with cron:

```bash
crontab -e

# Daily backup at 2 AM
0 2 * * * /opt/csms/backup.sh
```

### Restore from Backup

```bash
# Restore database
gunzip < /opt/csms/backups/db_20240101_020000.sql.gz | docker-compose exec -T postgres psql -U csms csms

# Restore files
tar -xzf /opt/csms/backups/files_20240101_020000.tar.gz -C /
```

## Performance Optimization

### Database Optimization

```bash
# Connect to database
docker-compose exec postgres psql -U csms -d csms

# Analyze query performance
EXPLAIN ANALYZE SELECT * FROM schedules WHERE semester_id = 1;

# Vacuum and analyze
VACUUM ANALYZE;
```

### Caching Strategy

- Redis caches frequently accessed data
- Frontend uses localStorage and IndexedDB
- HTTP caching headers configured

### Load Testing

```bash
# Using Apache Bench
ab -n 1000 -c 10 https://csms.local/

# Using wrk
wrk -t4 -c100 -d30s https://csms.local/
```

## Troubleshooting

### Service won't start

```bash
# Check logs
docker-compose logs backend

# Check configuration
docker-compose config

# Rebuild and restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Database connection issues

```bash
# Test connection
docker-compose exec postgres psql -U csms -c "SELECT 1"

# Check environment variables
docker-compose exec backend env | grep DATABASE
```

## Support

For deployment issues:
- Check logs: `docker-compose logs -f`
- Review configuration: `cat .env`
- Test health endpoint: `curl http://localhost:8000/health`
- Contact: devops@csms.local
