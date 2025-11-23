"""
SQLAlchemy models for the Complexity Explainer application.
"""

from datetime import datetime
from uuid import UUID as PyUUID, uuid4
from typing import Any

from sqlalchemy import CheckConstraint, Index, String, Text, Integer, DateTime, TypeDecorator
from sqlalchemy.dialects.postgresql import UUID as PostgreSQLUUID
from sqlalchemy.types import CHAR
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class GUID(TypeDecorator):
    """Platform-independent GUID type.
    
    Uses PostgreSQL's UUID type when available, otherwise uses
    CHAR(36) storing as stringified hex values.
    """
    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'postgresql':
            return dialect.type_descriptor(PostgreSQLUUID(as_uuid=True))
        else:
            return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            if isinstance(value, PyUUID):
                return str(value)
            return value

    def process_result_value(self, value, dialect):
        if value is None:
            return value
        elif dialect.name == 'postgresql':
            return value
        else:
            if isinstance(value, PyUUID):
                return value
            return PyUUID(value)


class AnalysisResult(Base):
    """
    Model for storing code analysis results.
    
    Attributes:
        id: Unique identifier (UUID)
        language: Programming language of the analyzed code
        code: The code snippet that was analyzed
        score: Complexity score (0-100)
        risk: Risk level classification (Low/Medium/High)
        explanation: Plain-English explanation from LLM
        suggestions: Refactoring suggestions from LLM
        created_at: Timestamp when the analysis was created
    """
    
    __tablename__ = "analysis_results"
    
    # Primary key
    id: Mapped[PyUUID] = mapped_column(
        GUID(),
        primary_key=True,
        default=uuid4,
        nullable=False
    )
    
    # Code metadata
    language: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        index=True
    )
    
    code: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    # Analysis results
    score: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )
    
    risk: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )
    
    explanation: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    suggestions: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )
    
    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True
    )
    
    # Table constraints
    __table_args__ = (
        CheckConstraint(
            "score >= 0 AND score <= 100",
            name="valid_score"
        ),
        CheckConstraint(
            "risk IN ('Low', 'Medium', 'High')",
            name="valid_risk"
        ),
        # Index for querying recent analyses
        Index("idx_created_at_desc", "created_at", postgresql_ops={"created_at": "DESC"}),
    )
    
    def __repr__(self) -> str:
        return (
            f"<AnalysisResult(id={self.id}, language={self.language}, "
            f"score={self.score}, risk={self.risk})>"
        )
