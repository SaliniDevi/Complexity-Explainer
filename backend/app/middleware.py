"""
FastAPI middleware for request tracking, logging, and security.
"""

import time
from typing import Callable
from uuid import uuid4

from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

from app.logging_config import get_logger, set_request_id, clear_request_id

logger = get_logger(__name__)

# Maximum request body size in bytes (50KB)
MAX_REQUEST_SIZE = 50 * 1024  # 50KB


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware for request/response logging and tracking.
    
    Features:
    - Generates unique request ID for each request
    - Logs request details (method, path, client)
    - Logs response details (status code, duration)
    - Adds request ID to response headers
    - Tracks performance metrics
    """
    
    def __init__(self, app: ASGIApp):
        """
        Initialize middleware.
        
        Args:
            app: ASGI application
        """
        super().__init__(app)
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Process request and response with logging.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware/handler in chain
            
        Returns:
            HTTP response
        """
        # Generate and set request ID
        request_id = request.headers.get('X-Request-ID', str(uuid4()))
        set_request_id(request_id)
        
        # Start timing
        start_time = time.time()
        
        # Log incoming request
        logger.info(
            f"Request started: {request.method} {request.url.path}",
            extra={
                'event': 'request_started',
                'method': request.method,
                'path': request.url.path,
                'query_params': str(request.query_params),
                'client_host': request.client.host if request.client else None,
                'user_agent': request.headers.get('user-agent'),
            }
        )
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log response
            logger.info(
                f"Request completed: {request.method} {request.url.path} - {response.status_code}",
                extra={
                    'event': 'request_completed',
                    'method': request.method,
                    'path': request.url.path,
                    'status_code': response.status_code,
                    'duration_ms': round(duration_ms, 2),
                }
            )
            
            # Add request ID to response headers
            response.headers['X-Request-ID'] = request_id
            
            return response
            
        except Exception as e:
            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000
            
            # Log error
            logger.error(
                f"Request failed: {request.method} {request.url.path}",
                extra={
                    'event': 'request_failed',
                    'method': request.method,
                    'path': request.url.path,
                    'duration_ms': round(duration_ms, 2),
                    'error': str(e),
                },
                exc_info=True
            )
            
            raise
        
        finally:
            # Clear request ID from context
            clear_request_id()


class RequestSizeLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware to enforce request body size limits.
    
    Prevents excessively large requests from consuming server resources.
    Maximum size: 50KB
    """
    
    def __init__(self, app: ASGIApp, max_size: int = MAX_REQUEST_SIZE):
        """
        Initialize middleware.
        
        Args:
            app: ASGI application
            max_size: Maximum request body size in bytes (default: 50KB)
        """
        super().__init__(app)
        self.max_size = max_size
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Check request size before processing.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware/handler in chain
            
        Returns:
            HTTP response
            
        Raises:
            HTTPException: If request body exceeds size limit
        """
        # Check Content-Length header if present
        content_length = request.headers.get('content-length')
        
        if content_length:
            try:
                content_length_int = int(content_length)
                if content_length_int > self.max_size:
                    logger.warning(
                        f"Request rejected: body size {content_length_int} exceeds limit {self.max_size}",
                        extra={
                            'event': 'request_size_exceeded',
                            'content_length': content_length_int,
                            'max_size': self.max_size,
                            'path': request.url.path,
                            'client_host': request.client.host if request.client else None,
                        }
                    )
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail={
                            "error": "RequestTooLarge",
                            "message": f"Request body size exceeds maximum allowed size of {self.max_size // 1024}KB",
                        }
                    )
            except ValueError:
                # Invalid Content-Length header, let it pass and fail later if needed
                pass
        
        # Process request
        response = await call_next(request)
        return response
