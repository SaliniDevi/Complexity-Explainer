# Makefile for Complexity Explainer
# Provides convenient commands for development and deployment

.PHONY: help dev prod build test clean logs migrate

# Default target
help:
	@echo "Complexity Explainer - Available Commands"
	@echo ""
	@echo "Development:"
	@echo "  make dev          - Start development environment"
	@echo "  make dev-backend  - Start backend in dev mode with hot-reload"
	@echo "  make dev-logs     - Follow development logs"
	@echo "  make dev-down     - Stop development environment"
	@echo ""
	@echo "Production:"
	@echo "  make prod         - Start production environment"
	@echo "  make prod-build   - Build production images"
	@echo "  make prod-logs    - Follow production logs"
	@echo "  make prod-down    - Stop production environment"
	@echo ""
	@echo "Database:"
	@echo "  make migrate      - Run database migrations"
	@echo "  make migrate-create NAME=<name> - Create new migration"
	@echo "  make db-backup    - Backup database"
	@echo "  make db-restore FILE=<file> - Restore database from backup"
	@echo ""
	@echo "Testing:"
	@echo "  make test         - Run all tests"
	@echo "  make test-backend - Run backend tests"
	@echo "  make test-coverage - Run tests with coverage report"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean        - Remove containers and volumes"
	@echo "  make logs         - View all logs"
	@echo "  make health       - Check application health"
	@echo "  make shell        - Open shell in backend container"

# Development commands
dev:
	docker-compose up

dev-backend:
	docker-compose --profile dev up backend-dev

dev-logs:
	docker-compose logs -f

dev-down:
	docker-compose down

# Production commands
prod:
	docker-compose -f docker-compose.prod.yml --env-file .env.production up -d

prod-build:
	docker-compose -f docker-compose.prod.yml --env-file .env.production build

prod-logs:
	docker-compose -f docker-compose.prod.yml logs -f

prod-down:
	docker-compose -f docker-compose.prod.yml down

# Database commands
migrate:
	docker-compose exec backend alembic upgrade head

migrate-create:
	@if [ -z "$(NAME)" ]; then \
		echo "Error: NAME is required. Usage: make migrate-create NAME=my_migration"; \
		exit 1; \
	fi
	docker-compose exec backend alembic revision --autogenerate -m "$(NAME)"

db-backup:
	@mkdir -p backups
	docker-compose exec postgres pg_dump -U postgres complexity_explainer > backups/backup_$$(date +%Y%m%d_%H%M%S).sql
	@echo "Backup created in backups/"

db-restore:
	@if [ -z "$(FILE)" ]; then \
		echo "Error: FILE is required. Usage: make db-restore FILE=backups/backup.sql"; \
		exit 1; \
	fi
	docker-compose exec -T postgres psql -U postgres complexity_explainer < $(FILE)

# Testing commands
test:
	docker-compose exec backend pytest

test-backend:
	docker-compose exec backend pytest tests/ -v

test-coverage:
	docker-compose exec backend pytest --cov=app --cov-report=html --cov-report=term

# Utility commands
clean:
	docker-compose down -v
	docker-compose -f docker-compose.prod.yml down -v

logs:
	docker-compose logs --tail=100

health:
	@echo "Checking application health..."
	@curl -s http://localhost:8000/health | python -m json.tool || echo "Backend is not responding"

shell:
	docker-compose exec backend /bin/bash

# Build commands
build:
	docker-compose build

build-backend:
	docker-compose build backend

# Kubernetes commands
k8s-deploy:
	kubectl apply -f backend/k8s-deployment.yaml

k8s-delete:
	kubectl delete -f backend/k8s-deployment.yaml

k8s-logs:
	kubectl logs -l app=complexity-explainer --tail=100 -f

k8s-status:
	kubectl get pods -l app=complexity-explainer
	kubectl get svc complexity-explainer-backend-service
	kubectl get hpa complexity-explainer-backend-hpa
