"""
FastAPI application for Complexity Explainer.

Provides REST API endpoints for code complexity analysis.
"""

from datetime import datetime
from typing import Annotated

from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import SQLAlchemyError
import httpx
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.config import get_settings
from app.database import get_db
from app.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    ErrorResponse,
    HealthResponse
)
from app.complexity_analyzer import ComplexityAnalyzer, classify_risk
from app.llm_service import OpenAIService
from app.repository import AnalysisRepository
from app.logging_config import setup_logging, get_logger, PerformanceLogger
from app.middleware import RequestLoggingMiddleware, RequestSizeLimitMiddleware

# Initialize settings
settings = get_settings()

# Configure logging
setup_logging(log_level=settings.log_level, use_json=True)
logger = get_logger(__name__)

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address)

# Initialize FastAPI app
app = FastAPI(
    title="Complexity Explainer API",
    description="Analyze code complexity and receive intelligent refactoring suggestions",
    version="1.0.0"
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Add request size limit middleware (must be first to reject large requests early)
app.add_middleware(RequestSizeLimitMiddleware, max_size=50 * 1024)  # 50KB

# Add request logging middleware
app.add_middleware(RequestLoggingMiddleware)

# Configure CORS with configurable origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_cors_origins_list(),
    allow_credentials=True,
    allow_methods=["GET", "POST"],  # Only allow needed methods
    allow_headers=["*"],
)


@app.post(
    "/api/analyze",
    response_model=AnalyzeResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Validation error"},
        429: {"model": ErrorResponse, "description": "Rate limit exceeded"},
        500: {"model": ErrorResponse, "description": "Internal server error"},
        503: {"model": ErrorResponse, "description": "Service unavailable"}
    },
    summary="Analyze code complexity",
    description="Submit code for complexity analysis and receive explanation, score, risk level, and refactoring suggestions"
)
@limiter.limit(f"{settings.rate_limit_per_minute}/minute")
async def analyze_code(
    request: Request,
    analyze_request: AnalyzeRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> AnalyzeResponse:
    """
    Analyze code complexity and generate insights.
    
    This endpoint:
    1. Validates the input code and language
    2. Calculates complexity metrics and score
    3. Classifies risk level
    4. Generates plain-English explanation via LLM
    5. Provides refactoring suggestions
    6. Persists results to database
    
    Args:
        request: AnalyzeRequest containing code and language
        db: Database session (injected)
    
    Returns:
        AnalyzeResponse with complete analysis results
    
    Raises:
        HTTPException 400: Invalid input (empty code, unsupported language)
        HTTPException 503: LLM service unavailable or timeout
        HTTPException 500: Internal server error (database, unexpected errors)
    """
    try:
        logger.info(
            f"Analyzing {analyze_request.language} code",
            extra={
                'language': analyze_request.language,
                'code_length': len(analyze_request.code),
                'event': 'analysis_started'
            }
        )
        
        # Step 1: Calculate complexity metrics
        with PerformanceLogger('complexity_analysis', logger):
            analyzer = ComplexityAnalyzer()
            metrics = analyzer.analyze(analyze_request.code, analyze_request.language)
            score = metrics.raw_score
        
        logger.info(
            f"Complexity score calculated: {score}",
            extra={
                'score': score,
                'nesting_depth': metrics.nesting_depth,
                'branch_count': metrics.branch_count,
                'lines_of_code': metrics.lines_of_code,
                'event': 'complexity_calculated'
            }
        )
        
        # Step 2: Classify risk level
        risk = classify_risk(int(score))
        
        logger.info(
            f"Risk level: {risk}",
            extra={'risk': risk, 'event': 'risk_classified'}
        )
        
        # Step 3: Generate LLM explanation and suggestions
        try:
            llm_service = OpenAIService()
            with PerformanceLogger('llm_generation', logger):
                llm_response = await llm_service.generate_explanation(
                    analyze_request.code,
                    analyze_request.language
                )
            
            explanation = llm_response.explanation
            # Join suggestions into a single string
            suggestions = "\n".join(f"• {s}" for s in llm_response.suggestions)
            
            logger.info(
                "LLM explanation generated successfully",
                extra={
                    'suggestions_count': len(llm_response.suggestions),
                    'event': 'llm_completed'
                }
            )
            
        except httpx.TimeoutException as e:
            logger.error(
                "LLM request timeout",
                extra={
                    'error_type': 'timeout',
                    'event': 'llm_timeout'
                },
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    "error": "ServiceTimeout",
                    "message": "The analysis service took too long to respond. Please try again.",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        except Exception as e:
            logger.error(
                "LLM service error",
                extra={
                    'error_type': 'llm_service_error',
                    'event': 'llm_failed'
                },
                exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail={
                    "error": "ServiceUnavailable",
                    "message": "The explanation service is currently unavailable. Please try again later.",
                    "timestamp": datetime.utcnow().isoformat()
                }
            )
        
        # Step 4: Persist to database
        try:
            repository = AnalysisRepository(db)
            with PerformanceLogger('database_persist', logger):
                analysis_result = await repository.create(
                    language=analyze_request.language,
                    code=analyze_request.code,
                    score=int(score),
                    risk=risk,
                    explanation=explanation,
                    suggestions=suggestions
                )
            
            analysis_id = str(analysis_result.id)
            logger.info(
                f"Analysis result persisted",
                extra={
                    'analysis_id': analysis_id,
                    'event': 'database_persisted'
                }
            )
            
        except SQLAlchemyError as e:
            # Log the error but don't fail the request
            # User still gets their analysis results
            logger.error(
                "Database error (non-blocking)",
                extra={
                    'error_type': 'database_error',
                    'event': 'database_failed'
                },
                exc_info=True
            )
            # Generate a temporary ID for the response
            from uuid import uuid4
            analysis_id = str(uuid4())
        
        # Step 5: Return complete analysis response
        logger.info(
            "Analysis completed successfully",
            extra={
                'analysis_id': analysis_id,
                'event': 'analysis_completed'
            }
        )
        
        return AnalyzeResponse(
            explanation=explanation,
            score=int(score),
            risk=risk,
            suggestions=suggestions,
            analysisId=analysis_id
        )
        
    except HTTPException:
        # Re-raise HTTP exceptions (already handled)
        raise
    
    except ValueError as e:
        # Handle validation errors from complexity analyzer
        logger.error(
            "Validation error",
            extra={
                'error_type': 'validation_error',
                'error_message': str(e),
                'event': 'validation_failed'
            },
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "ValidationError",
                "message": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    
    except Exception as e:
        # Catch-all for unexpected errors
        logger.error(
            "Unexpected error during analysis",
            extra={
                'error_type': 'unexpected_error',
                'event': 'analysis_failed'
            },
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "InternalServerError",
                "message": "An unexpected error occurred while processing your request.",
                "timestamp": datetime.utcnow().isoformat()
            }
        )


@app.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
    description="Check the health status of the API and its dependencies"
)
async def health_check(
    db: Annotated[AsyncSession, Depends(get_db)]
) -> HealthResponse:
    """
    Perform health check on the API and database.
    
    Verifies:
    - API is running
    - Database connection is active
    
    Args:
        db: Database session (injected)
    
    Returns:
        HealthResponse with status information
    """
    # Check database connectivity
    database_status = "disconnected"
    try:
        # Execute a simple query to verify connection
        from sqlalchemy import text
        await db.execute(text("SELECT 1"))
        database_status = "connected"
        logger.debug(
            "Health check: database connected",
            extra={'event': 'health_check', 'database': 'connected'}
        )
    except Exception as e:
        logger.error(
            "Health check: database connection failed",
            extra={'event': 'health_check', 'database': 'disconnected'},
            exc_info=True
        )
    
    # Determine overall status
    overall_status = "healthy" if database_status == "connected" else "unhealthy"
    
    return HealthResponse(
        status=overall_status,
        database=database_status,
        timestamp=datetime.utcnow()
    )


@app.get(
    "/",
    summary="Root endpoint",
    description="API information and status"
)
async def root():
    """Root endpoint providing API information."""
    return {
        "name": "Complexity Explainer API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "analyze": "/api/analyze",
            "health": "/health"
        }
    }


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Log startup information."""
    logger.info(
        "Starting Complexity Explainer API",
        extra={
            'event': 'startup',
            'version': '1.0.0',
            'log_level': settings.log_level,
            'cors_origins': settings.get_cors_origins_list(),
            'rate_limit': f"{settings.rate_limit_per_minute}/minute",
            'max_request_size': '50KB'
        }
    )


@app.on_event("shutdown")
async def shutdown_event():
    """Clean up resources on shutdown."""
    logger.info(
        "Shutting down Complexity Explainer API",
        extra={'event': 'shutdown'}
    )
    from app.database import close_db
    await close_db()
