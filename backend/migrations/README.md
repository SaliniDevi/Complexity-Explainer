# Database Migrations

This directory contains Alembic database migrations for the Complexity Explainer backend.

## Prerequisites

Ensure you have set up your environment variables in `.env` file:
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/complexity_explainer
```

## Running Migrations

### Apply all pending migrations
```bash
alembic upgrade head
```

### Rollback one migration
```bash
alembic downgrade -1
```

### Rollback to a specific revision
```bash
alembic downgrade <revision_id>
```

### View migration history
```bash
alembic history
```

### View current revision
```bash
alembic current
```

## Creating New Migrations

### Auto-generate migration from model changes
```bash
alembic revision --autogenerate -m "Description of changes"
```

### Create empty migration
```bash
alembic revision -m "Description of changes"
```

## Migration Files

- `env.py` - Alembic environment configuration (async support)
- `script.py.mako` - Template for new migration files
- `versions/` - Directory containing all migration scripts

## Notes

- Migrations run asynchronously using asyncpg
- The initial migration (001) creates the `analysis_results` table with:
  - UUID primary key
  - Indexes on `language` and `created_at`
  - Check constraints for `score` (0-100) and `risk` (Low/Medium/High)
- Always test migrations in a development environment first
- Migrations are automatically run on container startup in production
