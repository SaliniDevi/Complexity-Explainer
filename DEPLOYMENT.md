# Deployment Guide

This guide covers deploying the Complexity Explainer application in various environments.

## Table of Contents

- [Local Development](#local-development)
- [Production Deployment with Docker Compose](#production-deployment-with-docker-compose)
- [Kubernetes Deployment](#kubernetes-deployment)
- [Environment Variables](#environment-variables)
- [Health Checks](#health-checks)
- [Scaling](#scaling)

## Local Development

### Prerequisites

- Docker and Docker Compose installed
- OpenAI API key

### Quick Start

1. Clone the repository
2. Copy environment file:
   ```bash
   cp backend/.env.example backend/.env
   ```

3. Update `backend/.env` with your OpenAI API key

4. Start all services:
   ```bash
   docker-compose up
   ```

5. Access the application:
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Development Mode

To run the backend in development mode with hot-reload:

```bash
docker-compose --profile dev up backend-dev
```

This starts the backend on port 8001 with auto-reload enabled.

## Production Deployment with Docker Compose

### Prerequisites

- Docker and Docker Compose installed
- Production environment variables configured

### Setup

1. Copy production environment template:
   ```bash
   cp .env.production.example .env.production
   ```

2. Edit `.env.production` and fill in all required values:
   - `OPENAI_API_KEY`: Your OpenAI API key
   - `CORS_ORIGINS`: Your frontend domain(s)
   - `DATABASE_PASSWORD`: Secure database password
   - `VITE_API_URL`: Your backend API URL

3. Start production services:
   ```bash
   docker-compose -f docker-compose.prod.yml --env-file .env.production up -d
   ```

4. Verify deployment:
   ```bash
   curl http://localhost:8000/health
   ```

### Production Configuration

The production setup includes:

- **Multi-stage Docker build** for optimized image size
- **4 Uvicorn workers** for concurrent request handling
- **Automatic database migrations** on startup
- **Health checks** for container orchestration
- **Resource limits** to prevent resource exhaustion
- **Automatic restarts** on failure
- **Non-root user** for security

### Stopping Services

```bash
docker-compose -f docker-compose.prod.yml down
```

To remove volumes (database data):
```bash
docker-compose -f docker-compose.prod.yml down -v
```

## Kubernetes Deployment

### Prerequisites

- Kubernetes cluster (1.19+)
- kubectl configured
- Container registry for Docker images

### Build and Push Image

1. Build the Docker image:
   ```bash
   cd backend
   docker build -t your-registry/complexity-explainer-backend:latest .
   ```

2. Push to your container registry:
   ```bash
   docker push your-registry/complexity-explainer-backend:latest
   ```

### Configure Secrets

1. Edit `backend/k8s-deployment.yaml` and update:
   - Image name in Deployment spec
   - Database connection string in Secret
   - OpenAI API key in Secret
   - CORS origins in Deployment env

2. Or create secrets via kubectl:
   ```bash
   kubectl create secret generic backend-secrets \
     --from-literal=DATABASE_URL='postgresql+asyncpg://user:pass@host:5432/db' \
     --from-literal=OPENAI_API_KEY='sk-your-key-here'
   ```

### Deploy to Kubernetes

1. Apply the configuration:
   ```bash
   kubectl apply -f backend/k8s-deployment.yaml
   ```

2. Verify deployment:
   ```bash
   kubectl get pods -l app=complexity-explainer
   kubectl get svc complexity-explainer-backend-service
   ```

3. Check pod logs:
   ```bash
   kubectl logs -l app=complexity-explainer --tail=100
   ```

### Kubernetes Features

The deployment includes:

- **3 replicas** for high availability
- **Horizontal Pod Autoscaler** (2-10 pods based on CPU/memory)
- **Liveness probe** to restart unhealthy pods
- **Readiness probe** to control traffic routing
- **Startup probe** for graceful initialization
- **Resource limits** (512Mi memory, 500m CPU)
- **ClusterIP service** for internal communication

### Scaling

Manual scaling:
```bash
kubectl scale deployment complexity-explainer-backend --replicas=5
```

The HPA will automatically scale between 2-10 pods based on:
- CPU utilization > 70%
- Memory utilization > 80%

## Environment Variables

### Required Variables

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql+asyncpg://user:pass@host:5432/db` |
| `OPENAI_API_KEY` | OpenAI API key | `sk-proj-...` |
| `CORS_ORIGINS` | Allowed frontend origins | `https://app.example.com` |

### Optional Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `LLM_TIMEOUT` | LLM request timeout (seconds) | `30` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `RATE_LIMIT_PER_MINUTE` | API rate limit per IP | `100` |
| `WORKERS` | Number of Uvicorn workers | `4` |
| `PORT` | Server port | `8000` |

## Health Checks

The application provides a `/health` endpoint for monitoring:

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### Health Check Configuration

**Docker:**
- Interval: 30s
- Timeout: 10s
- Start period: 40s
- Retries: 3

**Kubernetes:**
- Liveness: 30s interval, 10s timeout
- Readiness: 5s interval, 3s timeout
- Startup: 5s interval, 12 retries (60s total)

## Scaling

### Vertical Scaling

Increase resources per container:

**Docker Compose:**
```yaml
deploy:
  resources:
    limits:
      cpus: '4'
      memory: 2G
```

**Kubernetes:**
```yaml
resources:
  limits:
    memory: "1Gi"
    cpu: "1000m"
```

### Horizontal Scaling

Increase number of instances:

**Docker Compose:**
```bash
docker-compose -f docker-compose.prod.yml up -d --scale backend=3
```

**Kubernetes:**
```bash
kubectl scale deployment complexity-explainer-backend --replicas=5
```

Or rely on HPA for automatic scaling.

## Database Migrations

Migrations run automatically on container startup via the entrypoint script.

To run migrations manually:

```bash
# Docker
docker-compose exec backend alembic upgrade head

# Kubernetes
kubectl exec -it <pod-name> -- alembic upgrade head
```

## Monitoring and Logs

### Docker Logs

```bash
# View logs
docker-compose logs -f backend

# View last 100 lines
docker-compose logs --tail=100 backend
```

### Kubernetes Logs

```bash
# View logs from all pods
kubectl logs -l app=complexity-explainer --tail=100

# Follow logs
kubectl logs -f deployment/complexity-explainer-backend

# View logs from specific pod
kubectl logs <pod-name>
```

### Structured Logging

The application uses structured JSON logging in production. Each log entry includes:
- Timestamp
- Log level
- Message
- Request ID (for tracing)
- Additional context fields

## Troubleshooting

### Container Won't Start

1. Check logs:
   ```bash
   docker-compose logs backend
   ```

2. Verify environment variables:
   ```bash
   docker-compose config
   ```

3. Check database connectivity:
   ```bash
   docker-compose exec backend pg_isready -h postgres
   ```

### Health Check Failing

1. Check application logs for errors
2. Verify database connection
3. Test health endpoint manually:
   ```bash
   docker-compose exec backend curl http://localhost:8000/health
   ```

### High Memory Usage

1. Reduce number of workers:
   ```bash
   WORKERS=2 docker-compose up
   ```

2. Adjust resource limits in docker-compose.yml

### Database Migration Errors

1. Check migration status:
   ```bash
   docker-compose exec backend alembic current
   ```

2. View migration history:
   ```bash
   docker-compose exec backend alembic history
   ```

3. Rollback if needed:
   ```bash
   docker-compose exec backend alembic downgrade -1
   ```

## Security Considerations

1. **Never commit secrets** to version control
2. **Use strong database passwords** in production
3. **Restrict CORS origins** to your frontend domain only
4. **Enable HTTPS** in production (use reverse proxy like nginx)
5. **Rotate API keys** regularly
6. **Monitor rate limits** and adjust as needed
7. **Keep dependencies updated** for security patches

## Backup and Recovery

### Database Backup

```bash
# Create backup
docker-compose exec postgres pg_dump -U postgres complexity_explainer > backup.sql

# Restore backup
docker-compose exec -T postgres psql -U postgres complexity_explainer < backup.sql
```

### Volume Backup

```bash
# Backup volume
docker run --rm -v complexity-explainer_postgres_data:/data -v $(pwd):/backup \
  alpine tar czf /backup/postgres-backup.tar.gz /data

# Restore volume
docker run --rm -v complexity-explainer_postgres_data:/data -v $(pwd):/backup \
  alpine tar xzf /backup/postgres-backup.tar.gz -C /
```

## Performance Tuning

### Uvicorn Workers

Recommended: `(2 x CPU cores) + 1`

Example for 4 CPU cores: `WORKERS=9`

### Database Connection Pool

Adjust in `app/database.py`:
- `pool_size`: Base connections (default: 5)
- `max_overflow`: Additional connections (default: 10)
- Total max connections: pool_size + max_overflow = 15

### Rate Limiting

Adjust based on expected traffic:
- Development: 100/minute
- Production: 1000/minute or higher

## Support

For issues or questions:
1. Check application logs
2. Review this deployment guide
3. Consult the main README.md
4. Check the API documentation at `/docs`
