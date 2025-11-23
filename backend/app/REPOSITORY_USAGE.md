# AnalysisRepository Usage Guide

## Overview

The `AnalysisRepository` class provides async CRUD operations for managing analysis results in the database.

## Usage

### Initialization

```python
from sqlalchemy.ext.asyncio import AsyncSession
from app.repository import AnalysisRepository

# Initialize with a database session
async def example(session: AsyncSession):
    repo = AnalysisRepository(session)
```

### Create Operation

Create and persist a new analysis result:

```python
analysis = await repo.create(
    language="python",
    code="def hello():\n    print('Hello, World!')",
    score=25,
    risk="Low",
    explanation="This is a simple function that prints a greeting.",
    suggestions="Consider adding a docstring to document the function."
)

print(f"Created analysis with ID: {analysis.id}")
```

### Get by ID Operation

Retrieve an analysis result by its UUID:

```python
from uuid import UUID

analysis_id = UUID("123e4567-e89b-12d3-a456-426614174000")
analysis = await repo.get_by_id(analysis_id)

if analysis:
    print(f"Found: {analysis.language} code with score {analysis.score}")
else:
    print("Analysis not found")
```

### List Recent Operation

Retrieve the most recent analysis results:

```python
# Get the 10 most recent analyses (default)
recent = await repo.list_recent()

# Get a specific number of recent analyses
recent = await repo.list_recent(limit=5)

for analysis in recent:
    print(f"{analysis.created_at}: {analysis.language} - {analysis.risk}")
```

## Error Handling

All methods raise `SQLAlchemyError` if database operations fail:

```python
from sqlalchemy.exc import SQLAlchemyError

try:
    analysis = await repo.create(
        language="python",
        code="test code",
        score=50,
        risk="Medium",
        explanation="Test explanation",
        suggestions="Test suggestions"
    )
except SQLAlchemyError as e:
    print(f"Database error: {e}")
    # Handle error appropriately
```

## Integration with FastAPI

Use with FastAPI dependency injection:

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.repository import AnalysisRepository

@app.post("/api/analyze")
async def analyze_code(
    request: AnalyzeRequest,
    db: AsyncSession = Depends(get_db)
):
    repo = AnalysisRepository(db)
    
    # Perform analysis...
    
    # Save to database
    analysis = await repo.create(
        language=request.language,
        code=request.code,
        score=complexity_score,
        risk=risk_level,
        explanation=llm_explanation,
        suggestions=llm_suggestions
    )
    
    return {"analysisId": str(analysis.id), ...}
```

## Testing

See `test_repository_manual.py` for a complete example of testing the repository operations.

To run tests:

```bash
# Using pytest (requires dependencies installed)
pytest tests/test_database.py -v

# Using manual test script
python test_repository_manual.py
```

## Requirements Satisfied

This repository implementation satisfies the following requirements:

- **Requirement 7.1**: Persists analysis results to PostgreSQL Database
- **Requirement 7.2**: Generates unique UUID identifiers
- **Requirement 7.3**: Records all required fields (language, code, score, risk, explanation, suggestions)
- **Requirement 7.4**: Records creation timestamp
- **Requirement 7.5**: Provides proper error handling for database failures
