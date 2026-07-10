# College Schedule Management System (CSMS)

A production-ready scheduling application for higher education and TVET institutions built with modern software engineering practices.

## 🏫 Overview

CSMS is a comprehensive timetable management system that:
- ✅ Works **online and offline** (PWA technology)
- ✅ **Auto-generates** optimized schedules
- ✅ Detects and highlights **conflicts**
- ✅ Manages instructor workloads
- ✅ Allocates rooms intelligently
- ✅ Generates comprehensive reports
- ✅ Supports AI-powered optimization
- ✅ Provides professional printing

## 🏗️ Architecture

### Technology Stack

**Frontend:**
- React 18+ with TypeScript
- Redux Toolkit for state management
- Material-UI for responsive design
- PWA with service workers
- SQLite/IndexedDB for offline storage
- Vite for fast builds

**Backend:**
- FastAPI (Python 3.11+)
- SQLAlchemy ORM
- PostgreSQL (production)
- SQLite (offline)
- JWT authentication
- Celery for async tasks

**Database:**
- PostgreSQL (online)
- SQLite (offline)
- Redis (caching)

**DevOps:**
- Docker & Docker Compose
- GitHub Actions for CI/CD
- Nginx reverse proxy

## 📦 Project Structure

```
csms/
├── frontend/               # React TypeScript application
│   ├── src/
│   │   ├── components/    # Reusable UI components
│   │   ├── modules/       # Feature modules
│   │   ├── store/         # Redux state management
│   │   ├── services/      # API & offline services
│   │   ├── hooks/         # Custom React hooks
│   │   ├── utils/         # Utility functions
│   │   ├── types/         # TypeScript interfaces
│   │   ├── db/            # SQLite/IndexedDB
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/               # FastAPI application
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # Business logic
│   │   ├── repositories/  # Data access layer
│   │   ├── middleware/    # Auth, logging, etc
│   │   └── core/          # Config, constants
│   ├── tests/
│   ├── migrations/        # Alembic database migrations
│   ├── requirements.txt
│   ├── main.py
│   └── .env.example
├── docs/                  # Documentation
│   ├── API.md            # API documentation
│   ├── DATABASE.md       # Database schema
│   ├── INSTALLATION.md   # Installation guide
│   ├── USER_MANUAL.md    # User manual
│   ├── ADMIN_MANUAL.md   # Administrator manual
│   └── ARCHITECTURE.md   # Architecture overview
├── docker-compose.yml    # Local development
├── docker-compose.prod.yml # Production
└── .github/workflows/     # CI/CD pipelines
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- Docker & Docker Compose
- PostgreSQL 14+

### Local Development

```bash
# Clone repository
git clone https://github.com/wackie053093/csms.git
cd csms

# Setup environment
cp .env.example .env
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# Start services with Docker
docker-compose up -d

# Initialize database
docker-compose exec backend python -m alembic upgrade head

# Load seed data
docker-compose exec backend python scripts/seed_data.py

# Access application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### Manual Setup

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python main.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## 📚 Core Modules

### 1. **Dashboard**
- Overview of upcoming schedules
- Quick statistics
- Recent activities
- Performance metrics

### 2. **Instructor Management**
- CRUD operations
- Workload tracking
- Unavailability settings
- Specialization management

### 3. **Program & Course Management**
- Organize programs and curricula
- Course definitions
- Subject management
- Prerequisites and dependencies

### 4. **Sections & Students**
- Section creation and management
- Student enrollment
- Student lists per section

### 5. **Infrastructure**
- Building management
- Room definitions
- Room capacity and features
- Equipment tracking

### 6. **Time Slots**
- Define working hours
- Time slot configuration
- Break management
- Lunch periods

### 7. **Academic Calendar**
- Semester management
- School year management
- Holiday definitions
- Academic events

### 8. **Scheduling Engine**
- Automatic timetable generation
- AI-powered optimization
- Constraint satisfaction
- Real-time conflict detection

### 9. **Conflict Management**
- Visual conflict highlighting
- AI-suggested resolutions
- Manual conflict resolution
- Conflict reports

### 10. **Reports & Analytics**
- Teaching load reports
- Room utilization
- Instructor schedules
- Student timetables
- Conflict analysis
- PDF/Excel exports

### 11. **System Administration**
- User account management
- Role-based access control
- Settings configuration
- Backup and restore
- Audit logs

### 12. **AI Features**
- Schedule optimization
- Conflict resolution suggestions
- Workload analysis
- Predictive analytics
- Chat assistant

## 🔐 Security Features

- ✅ JWT-based authentication
- ✅ Role-Based Access Control (RBAC)
- ✅ Password hashing (bcrypt)
- ✅ API rate limiting
- ✅ CORS protection
- ✅ Input validation
- ✅ SQL injection prevention
- ✅ HTTPS support
- ✅ Audit logging
- ✅ Session management

## 📱 Offline Capabilities

- **Progressive Web App (PWA)** with service workers
- **Offline Authentication** for authorized users
- **Local Database** using SQLite/IndexedDB
- **Automatic Sync** when internet is available
- **Conflict Resolution** for sync conflicts
- **Data Encryption** for sensitive information

## 🎨 UI/UX Features

- 🌙 Dark and Light theme modes
- 📱 Fully responsive design
- ♿ WCAG accessibility compliance
- 🧭 Intuitive navigation
- 🔄 Real-time updates
- 📊 Interactive charts and graphs
- 🎭 Drag-and-drop scheduling
- 🔍 Advanced search and filtering

## 📊 Database Schema

See [docs/DATABASE.md](docs/DATABASE.md) for comprehensive schema documentation.

## 🔧 API Documentation

See [docs/API.md](docs/API.md) for complete API reference.

Swagger UI available at `/docs` and ReDoc at `/redoc`

## 📖 Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [API Documentation](docs/API.md)
- [Database Schema](docs/DATABASE.md)
- [User Manual](docs/USER_MANUAL.md)
- [Administrator Manual](docs/ADMIN_MANUAL.md)
- [Architecture Overview](docs/ARCHITECTURE.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ --cov=app

# Frontend tests
cd frontend
npm run test

# E2E tests
npm run test:e2e
```

## 🐳 Docker Deployment

```bash
# Development
docker-compose up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

## 🚢 Production Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for detailed deployment instructions.

## 🤝 Contributing

1. Create a feature branch
2. Commit changes
3. Push to branch
4. Create Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📝 License

MIT License - See [LICENSE](LICENSE) file

## 👥 Support

For issues and support:
- 📧 Email: support@csms.local
- 📱 Phone: +1-XXX-XXX-XXXX
- 🌐 Website: https://csms.local

## 🎓 Credits

Developed for higher education and TVET institutions.

---

**Version:** 1.0.0  
**Last Updated:** 2026-07-10  
**Status:** Production Ready
