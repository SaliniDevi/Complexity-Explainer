"""
Database utility functions for health checks and connection management.
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_engine, get_session_factory


async def check_database_connection() -> bool:
    """
    Check if database connection is healthy.
    
    Returns:
        bool: True if connection is successful, False otherwise
    """
    try:
        session_factory = get_session_factory()
        async with session_factory() as session:
            # Execute a simple query to verify connection
            result = await session.execute(text("SELECT 1"))
            return result.scalar() == 1
    except Exception:
        return False


async def get_database_info() -> dict:
    """
    Get database connection information for health checks.
    
    Returns:
        dict: Database status information
    """
    try:
        is_connected = await check_database_connection()
        engine = get_engine()
        
        return {
            "connected": is_connected,
            "pool_size": engine.pool.size() if hasattr(engine.pool, 'size') else None,
            "checked_in_connections": engine.pool.checkedin() if hasattr(engine.pool, 'checkedin') else None,
        }
    except Exception as e:
        return {
            "connected": False,
            "error": str(e)
        }


async def run_migrations():
    """
    Run database migrations programmatically.
    This is useful for container startup scripts.
    """
    from alembic import command
    from alembic.config import Config
    
    # Load alembic configuration
    alembic_cfg = Config("alembic.ini")
    
    # Run migrations
    command.upgrade(alembic_cfg, "head")
