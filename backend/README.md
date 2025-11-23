# Complexity Explainer - Backend

A FastAPI-based REST API that analyzes code complexity and provides intelligent explanations using LLM integration.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Environment Variables](#environment-variables)
- [Installation](#installation)
- [Running Locally](#running-locally)
- [Running Tests](#running-tests)
- [Docker Deployment](#docker-deployment)
- [API Documentation](#api-documentation)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

## Overview

The backend service provides:
- Code complexity analysis using heuristic algorithms
- LLM-powered explanations and refactoring suggestions
- PostgreSQL persistence for analysis results
- RESTful API with comprehensive validation
- Health checks and monitoring endpoints

## Features

- ✅ **Complexity Analysis**: Calculates nesting depth, branch count, cyclomatic complexity, and LOC
- ✅ **Risk Classification**: Categorizes code as Low/Medium/High risk based on complexity score
- ✅ **LLM Integration**: OpenAI-powered explanations and refactoring suggestions
- ✅ **Database Persistence**: Stores all analysis results with UUID tracking
- ✅ **Async Operations**: Full async/await support for high performance
- ✅ **Rate Limiting**: 100 requests per minute per IP
- ✅ **CORS Support**: Configurable cross-origin resource sharing
- ✅ **Structured Logging**: JSON-formatted logs with request tracing
- ✅ **Health Checks**: Kubernetes-ready health endpoints

## Technology Stack

- **Framework**: FastAPI 0.109.0
- **Server**: Uvicorn with async workers
- **Database**: PostgreSQL 15+ with asyncpg driver
- **ORM**: SQLAlchemy 2.0 (async)
- **Validation**: Pydantic 2.5
- **LLM Client**: httpx (async HTTP)
- **Migrations**: Alembic
- **Testing**: pytest, pytest-asyncio, hypothesis

## Environment Variables

All configuration is managed through environment variables. Copy `.env.example` to `.env` and configure:

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string (async) | `postgresql+asyncpg://user:pass@localhost:5432/dbname` |
| `OPENAI_API_KEY` | OpenAI API key for LLM integration | `sk-...` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_TIMEOUT` | LLM request timeout in seconds | `30` |
| `CORS_ORIGINS` | Comma-separated allowed origins | `http://localhost:5173,http://localhost:3000` |
| `API_HOST` | API server host | `0.0.0.0` |
| `API_PORT` | API server port | `8000` |
| `LOG_LEVEL` | Logging level (DEBUG/INFO/WARNING/ERROR/CRITICAL) | `INFO` |
| `RATE_LIMIT_PER_MINUTE` | Max requests per minute per IP | `100` |
| `MAX_CODE_LENGTH` | Maximum code snippet length | `50000` |

### Getting an OpenAI API Key

1. Visit [OpenAI Platform](https://platform.openai.com/api-keys)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new secret key
5. Copy the key to your `.env` file

## Installation

### Prerequisites

- Python 3.11 or higher
- PostgreSQL 15 or higher
- pip or poetry for dependency management

### Step 1: Clone and Navigate

```bash
cd backend
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env with your configuration
# Required: DATABASE_URL, OPENAI_API_KEY
```

### Step 5: Set Up Database

```bash
# Run database migrations
alembic upgrade head
```

## Running Locally

### Option 1: Direct Python Execution

```bash
# Ensure virtual environment is activated
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Option 2: Using Docker Compose (Recommended)

```bash
# From project root directory
cd ..

# Set your OpenAI API key
export OPENAI_API_KEY=sk-your-key-here

# Start all services (backend + database)
docker-compose up -d backend

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

### Option 3: Development Mode with Hot Reload

```bash
# From project root
docker-compose --profile dev up backend-dev

# This runs on port 8001 with auto-reload on code changes
```

## Running Tests

The test suite includes unit tests, integration tests, and property-based tests using Hypothesis.

### Run All Tests

```bash
# Ensure you're in the backend directory
cd backend

# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage report
pytest --cov=app --cov-report=term-missing
```

### Run Specific Test Files

```bash
# Database tests
pytest tests/test_database.py -v

# Risk classification tests
pytest tests/test_risk_classification.py -v

# Security tests
pytest tests/test_security.py -v

# Logging tests
pytest tests/test_logging.py -v
```

### Run Tests in Docker

```bash
# From project root
docker-compose up -d backend

# Run tests inside container
docker-compose exec backend pytest -v

# Run with coverage
docker-compose exec backend pytest --cov=app --cov-report=term-missing
```

### Property-Based Tests

The project uses Hypothesis for property-based testing. These tests generate random inputs to verify correctness properties:

```bash
# Run property tests with verbose output
pytest tests/ -v -k "property"

# Run with more examples (default is 100)
pytest tests/ --hypothesis-show-statistics
```

### Test Structure

```
tests/
├── test_database.py          # Database model and CRUD tests
├── test_risk_classification.py  # Risk level classification tests
├── test_security.py          # Security and rate limiting tests
└── test_logging.py           # Logging configuration tests
```

## Docker Deployment

### Building the Docker Image

```bash
# From backend directory
docker build -t complexity-explainer-backend:latest .

# Or from project root
docker build -t complexity-explainer-backend:latest ./backend
```

### Running with Docker

```bash
# Run standalone container
docker run -d \
  --name complexity-backend \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/db \
  -e OPENAI_API_KEY=sk-your-key-here \
  complexity-explainer-backend:latest
```

### Docker Compose Production

```bash
# From project root
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f backend

# Stop services
docker-compose -f docker-compose.prod.yml down
```

### Kubernetes Deployment

A sample Kubernetes deployment configuration is provided in `k8s-deployment.yaml`:

```bash
# Create namespace
kubectl create namespace complexity-explainer

# Create secrets for sensitive data
kubectl create secret generic backend-secrets \
  --from-literal=database-url=postgresql+asyncpg://... \
  --from-literal=openai-api-key=sk-... \
  -n complexity-explainer

# Apply deployment
kubectl apply -f k8s-deployment.yaml -n complexity-explainer

# Check status
kubectl get pods -n complexity-explainer
kubectl get services -n complexity-explainer
```

### Health Checks

The Docker image includes health checks for container orchestration:

```yaml
healthcheck:
  test: ["CMD", "python", "-c", "import httpx; httpx.get('http://localhost:8000/health', timeout=5.0)"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
```

### Multi-Stage Build

The Dockerfile uses multi-stage builds for optimized image size:
- **Builder stage**: Installs dependencies
- **Runtime stage**: Minimal production image with only necessary files

## API Documentation

### Endpoints

#### POST /api/analyze

Analyze a code snippet and return complexity metrics with LLM-generated insights.

**Request Body:**
```json
{
  "code": "def example():\n    return True",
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
  "explanation": "This is a simple function that returns a boolean value...",
  "score": 15,
  "risk": "Low",
  "suggestions": "1. Consider adding docstring\n2. Add type hints",
  "analysisId": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Status Codes:**
- `200`: Success
- `400`: Validation error (empty code, invalid language, code too long)
- `500`: Server error
- `503`: LLM service unavailable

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

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Environment configuration
│   ├── database.py             # Database connection setup
│   ├── models.py               # SQLAlchemy models
│   ├── schemas.py              # Pydantic request/response models
│   ├── repository.py           # Database repository layer
│   ├── complexity_analyzer.py  # Complexity calculation logic
│   ├── llm_service.py          # LLM integration
│   ├── middleware.py           # Rate limiting and CORS
│   ├── logging_config.py       # Structured logging setup
│   └── db_utils.py             # Database utilities
├── tests/
│   ├── __init__.py
│   ├── test_database.py
│   ├── test_risk_classification.py
│   ├── test_security.py
│   └── test_logging.py
├── migrations/
│   ├── env.py                  # Alembic environment
│   ├── script.py.mako          # Migration template
│   └── versions/
│       └── 001_initial_schema.py
├── .env.example                # Example environment variables
├── .env.test                   # Test environment variables
├── requirements.txt            # Python dependencies
├── Dockerfile                  # Production Docker image
├── alembic.ini                 # Alembic configuration
├── k8s-deployment.yaml         # Kubernetes deployment
└── README.md                   # This file
```

## Troubleshooting

### Common Issues

#### 1. Configuration Validation Failed

**Error**: `Configuration validation failed: field required`

**Solution**: Ensure all required environment variables are set in `.env`:
```bash
# Check your .env file has:
DATABASE_URL=postgresql+asyncpg://...
OPENAI_API_KEY=sk-...
```

#### 2. Database Connection Error

**Error**: `could not connect to server: Connection refused`

**Solution**: 
- Ensure PostgreSQL is running: `pg_isready`
- Check DATABASE_URL format: `postgresql+asyncpg://user:pass@host:port/db`
- Verify network connectivity to database host

#### 3. Module Not Found

**Error**: `ModuleNotFoundError: No module named 'app'`

**Solution**:
```bash
# Ensure you're in the backend directory
cd backend

# Reinstall dependencies
pip install -r requirements.txt
```

#### 4. Alembic Migration Errors

**Error**: `Can't locate revision identified by 'xyz'`

**Solution**:
```bash
# Reset migrations (WARNING: drops all tables)
alembic downgrade base
alembic upgrade head

# Or start fresh
dropdb complexity_explainer
createdb complexity_explainer
alembic upgrade head
```

#### 5. OpenAI API Errors

**Error**: `401 Unauthorized` or `503 Service Unavailable`

**Solution**:
- Verify your API key is valid and active
- Check your OpenAI account has credits
- Ensure LLM_TIMEOUT is reasonable (default: 30s)
- Check OpenAI service status: https://status.openai.com

#### 6. Rate Limiting Issues

**Error**: `429 Too Many Requests`

**Solution**:
- Adjust `RATE_LIMIT_PER_MINUTE` in environment variables
- Implement request queuing on client side
- Use multiple API keys with load balancing

#### 7. Docker Build Failures

**Error**: `failed to solve with frontend dockerfile.v0`

**Solution**:
```bash
# Clear Docker cache
docker builder prune -a

# Rebuild without cache
docker build --no-cache -t complexity-explainer-backend:latest .
```

### Getting Help

- Check logs: `docker-compose logs -f backend`
- Enable debug logging: Set `LOG_LEVEL=DEBUG` in `.env`
- Review API docs: http://localhost:8000/docs
- Check health endpoint: http://localhost:8000/health

### Performance Tips

1. **Database Connection Pooling**: Configured automatically by SQLAlchemy
2. **Async Operations**: All I/O operations use async/await
3. **Worker Processes**: Use multiple uvicorn workers in production:
   ```bash
   uvicorn app.main:app --workers 4
   ```
4. **Caching**: Consider adding Redis for LLM response caching
5. **Rate Limiting**: Adjust based on your infrastructure capacity

## Additional Documentation

- [Logging Configuration](LOGGING.md) - Detailed logging setup and best practices
- [Repository Usage](app/REPOSITORY_USAGE.md) - Database repository patterns
- [Test Instructions](TEST_INSTRUCTIONS.md) - Comprehensive testing guide
- [Deployment Guide](../DEPLOYMENT.md) - Full deployment instructions

## License

See the main project README for license information.

## Contributing

See the main project README for contribution guidelines.
