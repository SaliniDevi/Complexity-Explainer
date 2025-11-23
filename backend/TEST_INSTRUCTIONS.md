# Running Database Tests

## Overview

The database tests verify that:
- SQLAlchemy models are correctly defined
- Database connections work properly
- CRUD operations function as expected
- Constraints and validations are enforced

## Prerequisites

1. Python 3.11+ installed
2. Dependencies installed from `requirements.txt`

## Running Tests Locally

### Option 1: Using Docker (Recommended)

```bash
# Build and start the backend container
docker-compose up -d backend

# Run tests inside the container
docker-compose exec backend pytest tests/test_database.py -v

# View test coverage
docker-compose exec backend pytest tests/test_database.py --cov=app --cov-report=term-missing
```

### Option 2: Local Python Environment

```bash
# Navigate to backend directory
cd backend

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest tests/test_database.py -v

# Run with coverage
pytest tests/test_database.py --cov=app --cov-report=term-missing
```

## Test Structure

The test file `tests/test_database.py` includes:

1. **test_analysis_result_creation**: Verifies creating new analysis records
2. **test_analysis_result_query**: Tests querying and filtering records
3. **test_analysis_result_score_constraint**: Validates score bounds (0-100)
4. **test_analysis_result_risk_values**: Ensures risk levels are valid (Low/Medium/High)
5. **test_analysis_result_uuid_generation**: Confirms UUID primary keys work
6. **test_analysis_result_timestamp**: Checks timestamp recording
7. **test_analysis_result_repr**: Tests string representation

## Notes

- Tests use SQLite in-memory database for speed and isolation
- Each test runs in its own transaction and is rolled back
- Tests are async-aware using `pytest-asyncio`
- No actual PostgreSQL connection is needed for these unit tests

## Troubleshooting

**Issue**: `ModuleNotFoundError: No module named 'app'`
- **Solution**: Make sure you're in the `backend` directory and have installed dependencies

**Issue**: `ImportError: cannot import name 'AsyncSession'`
- **Solution**: Ensure SQLAlchemy 2.0+ is installed: `pip install sqlalchemy[asyncio]>=2.0`

**Issue**: Tests hang or timeout
- **Solution**: Check that `pytest-asyncio` is installed and tests are marked with `@pytest.mark.asyncio`
