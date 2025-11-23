"""
Pydantic schemas for API request and response validation.
"""

from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class AnalyzeRequest(BaseModel):
    """
    Request model for code analysis endpoint.
    
    Validates:
    - code: non-empty string with max length 50,000 characters
    - language: one of the supported languages
    """
    code: str = Field(
        ...,
        min_length=1,
        max_length=50000,
        description="Source code to analyze"
    )
    language: Literal["java", "python", "javascript", "csharp", "sql", "yaml"] = Field(
        ...,
        description="Programming language of the code"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "code": "def factorial(n):\n    if n <= 1:\n        return 1\n    return n * factorial(n-1)",
                    "language": "python"
                }
            ]
        }
    }


class AnalyzeResponse(BaseModel):
    """
    Response model for successful code analysis.
    
    Contains all analysis results including:
    - explanation: Plain-English description
    - score: Complexity score (0-100)
    - risk: Risk level classification
    - suggestions: Refactoring recommendations
    - analysisId: Unique identifier for this analysis
    """
    explanation: str = Field(
        ...,
        description="Plain-English explanation of what the code does"
    )
    score: int = Field(
        ...,
        ge=0,
        le=100,
        description="Complexity score from 0 (simple) to 100 (complex)"
    )
    risk: Literal["Low", "Medium", "High"] = Field(
        ...,
        description="Risk level based on complexity score"
    )
    suggestions: str = Field(
        ...,
        description="Refactoring suggestions to improve code quality"
    )
    analysisId: str = Field(
        ...,
        description="Unique identifier for this analysis result"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "explanation": "This function calculates the factorial of a number using recursion.",
                    "score": 45,
                    "risk": "Medium",
                    "suggestions": "Consider adding input validation and using iteration instead of recursion for better performance.",
                    "analysisId": "123e4567-e89b-12d3-a456-426614174000"
                }
            ]
        }
    }


class ErrorResponse(BaseModel):
    """
    Response model for error conditions.
    
    Provides structured error information including:
    - error: Error type/category
    - message: User-friendly error message
    - details: Optional additional error details
    - timestamp: When the error occurred
    """
    error: str = Field(
        ...,
        description="Error type or category"
    )
    message: str = Field(
        ...,
        description="User-friendly error message"
    )
    details: Optional[dict] = Field(
        default=None,
        description="Optional additional error details"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp when the error occurred"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "error": "ValidationError",
                    "message": "Code snippet cannot be empty",
                    "details": {"field": "code"},
                    "timestamp": "2024-01-15T10:30:00Z"
                }
            ]
        }
    }


class HealthResponse(BaseModel):
    """
    Response model for health check endpoint.
    
    Indicates system health status including:
    - status: Overall system status
    - database: Database connectivity status
    - timestamp: When the health check was performed
    """
    status: str = Field(
        ...,
        description="Overall system status (healthy/unhealthy)"
    )
    database: str = Field(
        ...,
        description="Database connectivity status (connected/disconnected)"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="Timestamp of the health check"
    )
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "status": "healthy",
                    "database": "connected",
                    "timestamp": "2024-01-15T10:30:00Z"
                }
            ]
        }
    }
