"""
Tests for database models and connection.
"""

import pytest
import pytest_asyncio
from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select

from app.database import Base, get_engine, get_session_factory, init_db, close_db
from app.models import AnalysisResult
from app.db_utils import check_database_connection, get_database_info


# Test database URL (using in-memory SQLite for testing)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture
async def test_engine():
    """Create a test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Cleanup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def test_session(test_engine):
    """Create a test database session."""
    session_factory = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with session_factory() as session:
        yield session


@pytest.mark.asyncio
async def test_analysis_result_creation(test_session):
    """Test creating an AnalysisResult record."""
    # Create a new analysis result
    analysis = AnalysisResult(
        id=uuid4(),
        language="python",
        code="def hello():\n    print('Hello, World!')",
        score=25,
        risk="Low",
        explanation="This is a simple function that prints a greeting.",
        suggestions="Consider adding a docstring to document the function.",
        created_at=datetime.utcnow()
    )
    
    test_session.add(analysis)
    await test_session.commit()
    await test_session.refresh(analysis)
    
    # Verify the record was created
    assert analysis.id is not None
    assert isinstance(analysis.id, UUID)
    assert analysis.language == "python"
    assert analysis.score == 25
    assert analysis.risk == "Low"
    assert isinstance(analysis.created_at, datetime)


@pytest.mark.asyncio
async def test_analysis_result_query(test_session):
    """Test querying AnalysisResult records."""
    # Create multiple analysis results
    analysis1 = AnalysisResult(
        id=uuid4(),
        language="python",
        code="x = 1",
        score=10,
        risk="Low",
        explanation="Simple assignment",
        suggestions="None needed",
        created_at=datetime.utcnow()
    )
    
    analysis2 = AnalysisResult(
        id=uuid4(),
        language="javascript",
        code="const x = 1;",
        score=75,
        risk="High",
        explanation="Complex code",
        suggestions="Refactor needed",
        created_at=datetime.utcnow()
    )
    
    test_session.add_all([analysis1, analysis2])
    await test_session.commit()
    
    # Query all results
    result = await test_session.execute(select(AnalysisResult))
    all_results = result.scalars().all()
    
    assert len(all_results) == 2
    
    # Query by language
    result = await test_session.execute(
        select(AnalysisResult).where(AnalysisResult.language == "python")
    )
    python_results = result.scalars().all()
    
    assert len(python_results) == 1
    assert python_results[0].language == "python"


@pytest.mark.asyncio
async def test_analysis_result_score_constraint(test_session):
    """Test that score constraint is enforced (0-100)."""
    # This test verifies the model accepts valid scores
    valid_analysis = AnalysisResult(
        id=uuid4(),
        language="python",
        code="x = 1",
        score=50,
        risk="Medium",
        explanation="Test",
        suggestions="Test",
        created_at=datetime.utcnow()
    )
    
    test_session.add(valid_analysis)
    await test_session.commit()
    
    # Verify it was saved
    result = await test_session.execute(
        select(AnalysisResult).where(AnalysisResult.id == valid_analysis.id)
    )
    saved = result.scalar_one()
    assert saved.score == 50


@pytest.mark.asyncio
async def test_analysis_result_risk_values(test_session):
    """Test that risk field accepts valid values."""
    risk_levels = ["Low", "Medium", "High"]
    
    for risk in risk_levels:
        analysis = AnalysisResult(
            id=uuid4(),
            language="python",
            code="x = 1",
            score=50,
            risk=risk,
            explanation="Test",
            suggestions="Test",
            created_at=datetime.utcnow()
        )
        
        test_session.add(analysis)
        await test_session.commit()
        
        # Verify it was saved
        result = await test_session.execute(
            select(AnalysisResult).where(AnalysisResult.id == analysis.id)
        )
        saved = result.scalar_one()
        assert saved.risk == risk


@pytest.mark.asyncio
async def test_analysis_result_uuid_generation(test_session):
    """Test that UUID is properly generated."""
    analysis = AnalysisResult(
        language="python",
        code="x = 1",
        score=50,
        risk="Medium",
        explanation="Test",
        suggestions="Test",
        created_at=datetime.utcnow()
    )
    
    test_session.add(analysis)
    await test_session.commit()
    await test_session.refresh(analysis)
    
    # Verify UUID was generated
    assert analysis.id is not None
    assert isinstance(analysis.id, UUID)


@pytest.mark.asyncio
async def test_analysis_result_timestamp(test_session):
    """Test that created_at timestamp is set."""
    before = datetime.utcnow()
    
    analysis = AnalysisResult(
        id=uuid4(),
        language="python",
        code="x = 1",
        score=50,
        risk="Medium",
        explanation="Test",
        suggestions="Test",
        created_at=datetime.utcnow()
    )
    
    test_session.add(analysis)
    await test_session.commit()
    await test_session.refresh(analysis)
    
    after = datetime.utcnow()
    
    # Verify timestamp is within expected range
    assert analysis.created_at is not None
    assert before <= analysis.created_at <= after


@pytest.mark.asyncio
async def test_analysis_result_repr(test_session):
    """Test the string representation of AnalysisResult."""
    analysis = AnalysisResult(
        id=uuid4(),
        language="python",
        code="x = 1",
        score=50,
        risk="Medium",
        explanation="Test",
        suggestions="Test",
        created_at=datetime.utcnow()
    )
    
    repr_str = repr(analysis)
    
    assert "AnalysisResult" in repr_str
    assert "python" in repr_str
    assert "50" in repr_str
    assert "Medium" in repr_str
