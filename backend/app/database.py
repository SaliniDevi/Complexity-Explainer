"""
Database connection and session management.
Provides async database engine and session factory with connection pooling.
"""

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from sqlalchemy.pool import NullPool, QueuePool

from app.config import get_settings

# Base class for SQLAlchemy models
Base = declarative_base()

# Global engine and session factory
_engine = None
_async_session_factory = None


def get_engine():
    """
    Get or create the async database engine with connection pooling.
    
    Connection pooling configuration:
    - pool_size: 5 (number of connections to maintain)
    - max_overflow: 10 (additional connections when pool is exhausted)
    - pool_timeout: 30 seconds (wait time for available connection)
    - pool_recycle: 3600 seconds (recycle connections after 1 hour)
    """
    global _engine
    if _engine is None:
        settings = get_settings()
        
        # Configure connection pooling
        # Use NullPool for testing, QueuePool for production
        pool_class = QueuePool
        
        _engine = create_async_engine(
            settings.database_url,
            echo=False,  # Set to True for SQL query logging
            poolclass=pool_class,
            pool_size=5,
            max_overflow=10,
            pool_timeout=30,
            pool_recycle=3600,
            pool_pre_ping=True,  # Verify connections before using
        )
    return _engine


def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """Get or create the async session factory."""
    global _async_session_factory
    if _async_session_factory is None:
        engine = get_engine()
        _async_session_factory = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False,
        )
    return _async_session_factory


async def get_db() -> AsyncSession:
    """
    Dependency for FastAPI to get database session.
    
    Usage:
        @app.get("/endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            ...
    """
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables (for development/testing only)."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db():
    """Close database connections gracefully."""
    global _engine, _async_session_factory
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _async_session_factory = None
