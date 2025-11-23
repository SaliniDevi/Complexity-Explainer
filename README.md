# Complexity Explainer

A full-stack web application that analyzes code snippets and provides intelligent insights including complexity scoring, risk classification, plain-English explanations, and actionable refactoring suggestions powered by AI.

![Complexity Explainer Demo](docs/demo.gif)
<!-- TODO: Add demo GIF showing the application in action -->

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Quick Start](#quick-start)
- [Local Development](#local-development)
- [Running Tests](#running-tests)
- [Deployment](#deployment)
- [Project Structure](#project-structure)
- [API Documentation](#api-documentation)
- [Configuration](#configuration)
- [Available Commands](#available-commands)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

## Overview

Complexity Explainer helps developers understand and improve their code by providing:

- **Complexity Analysis**: Calculates a 0-100 complexity score based on nesting depth, branch count, cyclomatic complexity, and lines of code
- **Risk Classification**: Categorizes code as Low (green), Medium (yellow), or High (red) risk
- **AI-Powered Explanations**: Plain-English descriptions of what your code does using OpenAI
- **Refactoring Suggestions**: 3-5 actionable recommendations to improve code quality
- **Multi-Language Support**: Java, Python, JavaScript, C#, SQL, and YAML
- **Professional Editor**: VS Code-quality Monaco editor with syntax highlighting
- **Persistent History**: All analyses stored in PostgreSQL for future reference

## Features

### ✨ Core Features

- 🎯 **Instant Complexity Scoring** - Get objective metrics on code complexity
- 🚦 **Visual Risk Indicators** - Color-coded risk levels for quick assessment
- 🤖 **AI-Powered Insights** - LLM-generated explanations and suggestions
- 💾 **Analysis History** - All results persisted with UUID tracking
- ⚡ **Fast & Responsive** - Async processing with sub-second response times
- 🎨 **Modern UI** - Clean, intuitive interface built with React and TailwindCSS
- 📱 **Responsive Design** - Works seamlessly on desktop and mobile devices

### 🛡️ Production-Ready Features

- ✅ Rate limiting (100 requests/minute per IP)
- ✅ CORS configuration for secure cross-origin requests
- ✅ Structured JSON logging with request tracing
- ✅ Health check endpoints for monitoring
- ✅ Automatic database migrations
- ✅ Docker and Kubernetes ready
- ✅ Horizontal pod autoscaling
- ✅ Comprehensive error handling
- ✅ Input validation and sanitization

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                         User Browser                         │
│                    (React SPA + Monaco)                      │
└────────────────────────┬────────────────────────────────────┘
                         │ HTTPS/REST
                         ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │   API Layer  │  │  Complexity  │  │  Repository  │      │
│  │  (FastAPI)   │→ │   Analyzer   │→ │    Layer     │      │
│  └──────────────┘  └──────────────┘  └──────┬───────┘      │
│         │                                     │               │
│         ▼                                     ▼               │
│  ┌──────────────┐                    ┌──────────────┐       │
│  │ LLM Service  │                    │  PostgreSQL  │       │
│  │  (OpenAI)    │                    │   Database   │       │
│  └──────────────┘                    └──────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

### Request Flow

1. **User submits code** via Monaco editor in React frontend
2. **Frontend validates** input (non-empty, valid language)
3. **API receives request** and validates against schema
4. **Complexity Analyzer** calculates metrics (nesting, branches, cyclomatic complexity, LOC)
5. **Risk Classifier** maps score to Low/Medium/High
6. **LLM Service** generates explanation and refactoring suggestions
7. **Repository Layer** persists results to PostgreSQL
8. **API returns response** with all analysis data
9. **Frontend displays** results with color-coded risk indicators

### Component Responsibilities

**Frontend (React + TypeScript)**
- User interface and interaction
- Code editor with syntax highlighting
- Input validation
- Results visualization
- Error handling and display

**Backend (FastAPI + Python)**
- REST API endpoints
- Request validation with Pydantic
- Complexity calculation algorithms
- LLM integration and prompt engineering
- Database persistence
- Rate limiting and security
- Structured logging

**Database (PostgreSQL)**
- Analysis results storage
- UUID-based identification
- Timestamp tracking
- Indexed queries for performance

**LLM Service (OpenAI)**
- Plain-English explanations
- Refactoring suggestions
- Context-aware analysis

## Technology Stack

### Frontend

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 18.2.0 | UI framework |
| TypeScript | 5.2.2 | Type safety |
| Vite | 5.0.0 | Build tool and dev server |
| TailwindCSS | 3.3.5 | Styling framework |
| Monaco Editor | 4.6.0 | Code editor component |
| Axios | 1.6.2 | HTTP client |
| React Query | 5.8.4 | State management |

### Backend

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.11+ | Programming language |
| FastAPI | 0.109.0 | Web framework |
| SQLAlchemy | 2.0 | ORM (async) |
| PostgreSQL | 15+ | Database |
| Pydantic | 2.5 | Data validation |
| asyncpg | - | Async PostgreSQL driver |
| httpx | - | Async HTTP client |
| Alembic | - | Database migrations |
| pytest | - | Testing framework |
| Hypothesis | - | Property-based testing |

### Infrastructure

- **Docker** - Containerization
- **Docker Compose** - Local orchestration
- **Kubernetes** - Production orchestration
- **Uvicorn** - ASGI server
- **Vercel** - Frontend hosting (recommended)
- **AWS/GCP/Azure** - Backend hosting options

## Quick Start

### Prerequisites

- **Docker** and **Docker Compose** installed
- **OpenAI API key** ([Get one here](https://platform.openai.com/api-keys))
- **Node.js 18+** (for local frontend development)
- **Python 3.11+** (for local backend development)

### Running with Docker Compose (Recommended)

This is the fastest way to get the full stack running:

```bash
# 1. Clone the repository
git clone <repository-url>
cd complexity-explainer

# 2. Copy environment files
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env

# 3. Add your OpenAI API key to backend/.env
echo "OPENAI_API_KEY=sk-your-key-here" >> backend/.env

# 4. Start all services (frontend, backend, database)
docker-compose up

# Or run in detached mode
docker-compose up -d
```

The application will be available at:
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### First Analysis

1. Open http://localhost:5173 in your browser
2. Select a programming language from the dropdown
3. Paste or type code in the Monaco editor
4. Click "Analyze Code"
5. View your complexity score, risk level, explanation, and suggestions!

![Analysis Results](docs/screenshot-results.png)
<!-- TODO: Add screenshot of analysis results -->

## Local Development

For active development with hot-reload:

### Backend Development

```bash
# Navigate to backend directory
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY and DATABASE_URL

# Run database migrations
alembic upgrade head

# Start development server with hot-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000

### Frontend Development

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Copy and configure environment
cp .env.example .env
# Edit .env and set VITE_API_URL=http://localhost:8000

# Start development server with hot-reload
npm run dev
```

Frontend will be available at http://localhost:5173

### Database Setup

If running locally without Docker:

```bash
# Install PostgreSQL 15+
# Create database
createdb complexity_explainer

# Set DATABASE_URL in backend/.env
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/complexity_explainer

# Run migrations
cd backend
alembic upgrade head
```

## Running Tests

### Backend Tests

The backend includes unit tests, integration tests, and property-based tests:

```bash
# Navigate to backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=html --cov-report=term-missing

# Run specific test file
pytest tests/test_database.py -v

# Run property-based tests
pytest tests/ -v -k "property"
```

### Test Coverage

The test suite covers:
- ✅ Database models and CRUD operations
- ✅ Risk classification logic
- ✅ Security and rate limiting
- ✅ Logging configuration
- ✅ Property-based tests for correctness

Target coverage: 80%+

### Running Tests in Docker

```bash
# From project root
docker-compose up -d backend

# Run tests inside container
docker-compose exec backend pytest -v

# Run with coverage
docker-compose exec backend pytest --cov=app --cov-report=term-missing
```

## Deployment

### Production Deployment Options

#### Option 1: Docker Compose (Simple)

Best for small-scale deployments or single-server setups:

```bash
# Copy production environment template
cp .env.production.example .env.production

# Edit .env.production with your values
# - OPENAI_API_KEY
# - CORS_ORIGINS (your frontend domain)
# - DATABASE_PASSWORD (secure password)
# - VITE_API_URL (your backend URL)

# Start production services
docker-compose -f docker-compose.prod.yml --env-file .env.production up -d

# Verify deployment
curl http://localhost:8000/health
```

#### Option 2: Kubernetes (Scalable)

Best for production environments requiring high availability:

```bash
# Build and push Docker image
cd backend
docker build -t your-registry/complexity-explainer-backend:latest .
docker push your-registry/complexity-explainer-backend:latest

# Create Kubernetes secrets
kubectl create secret generic backend-secrets \
  --from-literal=DATABASE_URL='postgresql+asyncpg://...' \
  --from-literal=OPENAI_API_KEY='sk-...'

# Deploy to Kubernetes
kubectl apply -f backend/k8s-deployment.yaml

# Check status
kubectl get pods -l app=complexity-explainer
kubectl get svc complexity-explainer-backend-service
```

Features:
- 3 replicas for high availability
- Horizontal pod autoscaling (2-10 pods)
- Health checks (liveness, readiness, startup)
- Resource limits and requests
- ClusterIP service

#### Option 3: Frontend on Vercel

Recommended for frontend deployment:

1. Push code to GitHub/GitLab
2. Import project in [Vercel Dashboard](https://vercel.com)
3. Set root directory to `frontend`
4. Add environment variable: `VITE_API_URL=https://your-backend-api.com`
5. Deploy!

Vercel provides:
- Automatic deployments from Git
- Global CDN distribution
- Preview deployments for PRs
- Zero-config setup

### Deployment Checklist

- [ ] Backend deployed and accessible
- [ ] Database created and migrations run
- [ ] Environment variables configured
- [ ] CORS origins set to frontend domain
- [ ] OpenAI API key valid and has credits
- [ ] Health check endpoint responding
- [ ] Frontend deployed
- [ ] Frontend API URL points to backend
- [ ] SSL/HTTPS enabled
- [ ] Rate limiting configured
- [ ] Logging and monitoring set up

For detailed deployment instructions, see [DEPLOYMENT.md](DEPLOYMENT.md).

## Project Structure

```
complexity-explainer/
├── backend/                      # Python FastAPI backend
│   ├── app/
│   │   ├── main.py              # FastAPI application entry point
│   │   ├── config.py            # Environment configuration
│   │   ├── database.py          # Database connection setup
│   │   ├── models.py            # SQLAlchemy models
│   │   ├── schemas.py           # Pydantic request/response models
│   │   ├── repository.py        # Database repository layer
│   │   ├── complexity_analyzer.py  # Complexity calculation
│   │   ├── llm_service.py       # LLM integration (OpenAI)
│   │   ├── middleware.py        # Rate limiting and CORS
│   │   ├── logging_config.py    # Structured logging
│   │   └── db_utils.py          # Database utilities
│   ├── tests/                   # Test suite
│   │   ├── test_database.py
│   │   ├── test_risk_classification.py
│   │   ├── test_security.py
│   │   └── test_logging.py
│   ├── migrations/              # Alembic database migrations
│   │   └── versions/
│   ├── .env.example             # Environment template
│   ├── requirements.txt         # Python dependencies
│   ├── Dockerfile               # Production Docker image
│   ├── k8s-deployment.yaml      # Kubernetes configuration
│   └── README.md                # Backend documentation
│
├── frontend/                    # React TypeScript frontend
│   ├── src/
│   │   ├── components/          # React components
│   │   │   ├── CodeEditor.tsx   # Monaco editor
│   │   │   ├── AnalysisForm.tsx # Form with validation
│   │   │   ├── ResultsDisplay.tsx  # Results visualization
│   │   │   └── ErrorBoundary.tsx   # Error handling
│   │   ├── services/
│   │   │   └── api.ts           # API client
│   │   ├── types/
│   │   │   └── index.ts         # TypeScript types
│   │   ├── config/
│   │   │   └── env.ts           # Environment validation
│   │   ├── App.tsx              # Main application
│   │   ├── main.tsx             # Entry point
│   │   └── index.css            # Global styles
│   ├── .env.example             # Environment template
│   ├── package.json             # Node dependencies
│   ├── vite.config.ts           # Vite configuration
│   ├── tailwind.config.js       # TailwindCSS theme
│   ├── Dockerfile.dev           # Development Docker image
│   └── README.md                # Frontend documentation
│
├── .kiro/                       # Kiro spec files
│   └── specs/complexity-explainer/
│       ├── requirements.md      # Feature requirements
│       ├── design.md            # Design document
│       └── tasks.md             # Implementation tasks
│
├── docker-compose.yml           # Development orchestration
├── docker-compose.prod.yml      # Production orchestration
├── Makefile                     # Convenient commands
├── DEPLOYMENT.md                # Deployment guide
├── QUICKSTART.md                # Quick start guide
└── README.md                    # This file
```

## API Documentation

### Endpoints

#### POST /api/analyze

Analyze a code snippet and return complexity metrics with AI-generated insights.

**Request:**
```json
{
  "code": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)",
  "language": "python"
}
```

**Supported Languages:**
- `java`
- `python`
- `javascript`
- `csharp`
- `sql`
- `yaml`

**Response:**
```json
{
  "explanation": "This function calculates the factorial of a number using recursion...",
  "score": 42,
  "risk": "Medium",
  "suggestions": "1. Add input validation for negative numbers\n2. Consider iterative approach for better performance\n3. Add docstring with examples",
  "analysisId": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Status Codes:**
- `200` - Success
- `400` - Validation error (empty code, invalid language, code too long)
- `500` - Server error
- `503` - LLM service unavailable

#### GET /health

Check service health and database connectivity.

**Response:**
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Interactive Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

### Backend Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `DATABASE_URL` | Yes | PostgreSQL connection string | - |
| `OPENAI_API_KEY` | Yes | OpenAI API key | - |
| `CORS_ORIGINS` | No | Allowed frontend origins | `http://localhost:5173` |
| `LLM_TIMEOUT` | No | LLM request timeout (seconds) | `30` |
| `LOG_LEVEL` | No | Logging level | `INFO` |
| `RATE_LIMIT_PER_MINUTE` | No | Max requests per IP | `100` |
| `MAX_CODE_LENGTH` | No | Max code snippet length | `50000` |

### Frontend Environment Variables

| Variable | Required | Description | Default |
|----------|----------|-------------|---------|
| `VITE_API_URL` | Yes | Backend API base URL | - |

### Getting an OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new secret key
5. Copy the key to your `backend/.env` file

## Available Commands

Use the Makefile for convenient operations:

```bash
# Show all available commands
make help

# Development
make dev              # Start development environment
make dev-backend      # Start backend with hot-reload
make dev-logs         # Follow development logs
make dev-down         # Stop development environment

# Production
make prod             # Start production environment
make prod-build       # Build production images
make prod-logs        # Follow production logs
make prod-down        # Stop production environment

# Database
make migrate          # Run database migrations
make migrate-create NAME=my_migration  # Create new migration
make db-backup        # Backup database
make db-restore FILE=backup.sql        # Restore database

# Testing
make test             # Run all tests
make test-backend     # Run backend tests
make test-coverage    # Run tests with coverage

# Utilities
make clean            # Remove containers and volumes
make logs             # View all logs
make health           # Check application health
make shell            # Open shell in backend container
```

## Troubleshooting

### Common Issues

#### Backend won't start

**Error**: `Configuration validation failed`

**Solution**: Ensure all required environment variables are set in `backend/.env`:
```bash
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/complexity_explainer
OPENAI_API_KEY=sk-your-key-here
```

#### Database connection error

**Error**: `could not connect to server`

**Solution**:
- Ensure PostgreSQL is running: `docker-compose ps`
- Check DATABASE_URL format
- Verify network connectivity

#### Frontend can't reach backend

**Error**: `Network Error` or `ERR_CONNECTION_REFUSED`

**Solution**:
- Ensure backend is running: `curl http://localhost:8000/health`
- Check `VITE_API_URL` in `frontend/.env`
- Verify CORS origins in backend configuration

#### OpenAI API errors

**Error**: `401 Unauthorized` or `503 Service Unavailable`

**Solution**:
- Verify API key is valid
- Check OpenAI account has credits
- Check OpenAI service status: https://status.openai.com

### Getting Help

1. Check application logs: `make logs`
2. Check health endpoint: `curl http://localhost:8000/health`
3. Review API documentation: http://localhost:8000/docs
4. Enable debug logging: Set `LOG_LEVEL=DEBUG` in `backend/.env`
5. Consult detailed READMEs:
   - [Backend README](backend/README.md)
   - [Frontend README](frontend/README.md)
   - [Deployment Guide](DEPLOYMENT.md)

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes
4. Run tests: `make test`
5. Commit with clear messages: `git commit -m "Add feature X"`
6. Push to your fork: `git push origin feature/my-feature`
7. Open a pull request

### Development Guidelines

- Follow existing code style
- Add tests for new features
- Update documentation
- Ensure all tests pass
- Keep commits atomic and well-described

## License

MIT License - see LICENSE file for details

---

**Built with ❤️ using React, FastAPI, and OpenAI**

For detailed documentation:
- [Backend Documentation](backend/README.md)
- [Frontend Documentation](frontend/README.md)
- [Deployment Guide](DEPLOYMENT.md)
- [Quick Start Guide](QUICKSTART.md)
