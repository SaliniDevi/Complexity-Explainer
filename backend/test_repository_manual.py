"""
Manual test script for AnalysisRepository.
Run this to verify the repository implementation works correctly.
"""

import asyncio
from uuid import uuid4
from datetime import datetime

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.database import Base
from app.repository import AnalysisRepository
from app.models import AnalysisResult


# Test database URL (using in-memory SQLite)
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


async def test_repository():
    """Test the AnalysisRepository CRUD operations."""
    
    # Create test engine and session
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create session factory
    session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with session_factory() as session:
        repo = AnalysisRepository(session)
        
        print("Testing AnalysisRepository...")
        print("-" * 50)
        
        # Test 1: Create operation
        print("\n1. Testing create operation...")
        analysis = await repo.create(
            language="python",
            code="def hello():\n    print('Hello, World!')",
            score=25,
            risk="Low",
            explanation="This is a simple function that prints a greeting.",
            suggestions="Consider adding a docstring to document the function."
        )
        
        print(f"✓ Created analysis with ID: {analysis.id}")
        print(f"  Language: {analysis.language}")
        print(f"  Score: {analysis.score}")
        print(f"  Risk: {analysis.risk}")
        assert analysis.id is not None
        assert analysis.language == "python"
        assert analysis.score == 25
        assert analysis.risk == "Low"
        
        # Test 2: Get by ID operation
        print("\n2. Testing get_by_id operation...")
        retrieved = await repo.get_by_id(analysis.id)
        
        print(f"✓ Retrieved analysis with ID: {retrieved.id}")
        assert retrieved is not None
        assert retrieved.id == analysis.id
        assert retrieved.language == "python"
        assert retrieved.score == 25
        
        # Test 3: Get by ID with non-existent ID
        print("\n3. Testing get_by_id with non-existent ID...")
        non_existent = await repo.get_by_id(uuid4())
        
        print(f"✓ Non-existent ID returned: {non_existent}")
        assert non_existent is None
        
        # Test 4: Create multiple records for list_recent test
        print("\n4. Creating multiple records...")
        for i in range(5):
            await repo.create(
                language=f"language_{i}",
                code=f"code_{i}",
                score=i * 10,
                risk="Low" if i < 3 else "Medium",
                explanation=f"Explanation {i}",
                suggestions=f"Suggestions {i}"
            )
        print(f"✓ Created 5 additional records")
        
        # Test 5: List recent operation
        print("\n5. Testing list_recent operation...")
        recent = await repo.list_recent(limit=3)
        
        print(f"✓ Retrieved {len(recent)} recent records")
        assert len(recent) == 3
        
        # Verify ordering (most recent first)
        for i in range(len(recent) - 1):
            assert recent[i].created_at >= recent[i + 1].created_at
        print(f"✓ Records are ordered by created_at descending")
        
        # Test 6: List recent with larger limit
        print("\n6. Testing list_recent with limit=10...")
        all_recent = await repo.list_recent(limit=10)
        
        print(f"✓ Retrieved {len(all_recent)} records (total created: 6)")
        assert len(all_recent) == 6  # We created 6 total
        
        # Test 7: Error handling - invalid score
        print("\n7. Testing error handling...")
        try:
            # This should work at the repository level but might fail at DB constraint level
            invalid = await repo.create(
                language="python",
                code="test",
                score=150,  # Invalid score
                risk="Low",
                explanation="Test",
                suggestions="Test"
            )
            print(f"⚠ Created record with invalid score (constraint not enforced in SQLite)")
        except Exception as e:
            print(f"✓ Caught expected error: {type(e).__name__}")
        
        print("\n" + "=" * 50)
        print("All tests passed! ✓")
        print("=" * 50)
    
    # Cleanup
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(test_repository())
