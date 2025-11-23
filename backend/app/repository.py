"""
Repository layer for database operations.
Provides async CRUD operations for analysis results.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError

from app.models import AnalysisResult
from app.logging_config import get_logger

logger = get_logger(__name__)


class AnalysisRepository:
    """
    Repository for managing AnalysisResult database operations.
    
    Provides async CRUD operations with proper error handling.
    """
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository with database session.
        
        Args:
            session: SQLAlchemy async session
        """
        self.session = session
    
    async def create(
        self,
        language: str,
        code: str,
        score: int,
        risk: str,
        explanation: str,
        suggestions: str
    ) -> AnalysisResult:
        """
        Create and persist a new analysis result.
        
        Args:
            language: Programming language of the code
            code: The code snippet that was analyzed
            score: Complexity score (0-100)
            risk: Risk level (Low/Medium/High)
            explanation: Plain-English explanation from LLM
            suggestions: Refactoring suggestions from LLM
        
        Returns:
            AnalysisResult: The created analysis result with generated ID
        
        Raises:
            SQLAlchemyError: If database operation fails
        """
        try:
            analysis = AnalysisResult(
                language=language,
                code=code,
                score=score,
                risk=risk,
                explanation=explanation,
                suggestions=suggestions,
                created_at=datetime.utcnow()
            )
            
            self.session.add(analysis)
            await self.session.commit()
            await self.session.refresh(analysis)
            
            logger.debug(
                "Created analysis result",
                extra={
                    'analysis_id': str(analysis.id),
                    'language': language,
                    'score': score,
                    'risk': risk,
                    'event': 'repository_create'
                }
            )
            
            return analysis
            
        except SQLAlchemyError as e:
            await self.session.rollback()
            logger.error(
                "Failed to create analysis result",
                extra={'event': 'repository_create_failed'},
                exc_info=True
            )
            raise SQLAlchemyError(
                f"Failed to create analysis result: {str(e)}"
            ) from e
    
    async def get_by_id(self, analysis_id: UUID) -> Optional[AnalysisResult]:
        """
        Retrieve an analysis result by its ID.
        
        Args:
            analysis_id: UUID of the analysis result
        
        Returns:
            AnalysisResult if found, None otherwise
        
        Raises:
            SQLAlchemyError: If database operation fails
        """
        try:
            result = await self.session.execute(
                select(AnalysisResult).where(AnalysisResult.id == analysis_id)
            )
            analysis = result.scalar_one_or_none()
            
            logger.debug(
                "Retrieved analysis result",
                extra={
                    'analysis_id': str(analysis_id),
                    'found': analysis is not None,
                    'event': 'repository_get'
                }
            )
            
            return analysis
            
        except SQLAlchemyError as e:
            logger.error(
                "Failed to retrieve analysis result",
                extra={
                    'analysis_id': str(analysis_id),
                    'event': 'repository_get_failed'
                },
                exc_info=True
            )
            raise SQLAlchemyError(
                f"Failed to retrieve analysis result {analysis_id}: {str(e)}"
            ) from e
    
    async def list_recent(self, limit: int = 10) -> list[AnalysisResult]:
        """
        Retrieve the most recent analysis results.
        
        Args:
            limit: Maximum number of results to return (default: 10)
        
        Returns:
            List of AnalysisResult ordered by created_at descending
        
        Raises:
            SQLAlchemyError: If database operation fails
        """
        try:
            result = await self.session.execute(
                select(AnalysisResult)
                .order_by(AnalysisResult.created_at.desc())
                .limit(limit)
            )
            results = list(result.scalars().all())
            
            logger.debug(
                "Retrieved recent analysis results",
                extra={
                    'count': len(results),
                    'limit': limit,
                    'event': 'repository_list'
                }
            )
            
            return results
            
        except SQLAlchemyError as e:
            logger.error(
                "Failed to retrieve recent analysis results",
                extra={'event': 'repository_list_failed'},
                exc_info=True
            )
            raise SQLAlchemyError(
                f"Failed to retrieve recent analysis results: {str(e)}"
            ) from e
