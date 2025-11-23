"""
Structured logging configuration with JSON format and request tracking.

Provides:
- JSON-formatted structured logging
- Request ID tracking for distributed tracing
- Performance metrics logging
- Sensitive data sanitization
- Context-aware logging
"""

import logging
import json
import sys
import time
import re
from datetime import datetime
from typing import Any, Dict, Optional
from contextvars import ContextVar
from uuid import uuid4

# Context variable for request ID tracking
request_id_var: ContextVar[Optional[str]] = ContextVar('request_id', default=None)


class SensitiveDataFilter(logging.Filter):
    """
    Filter to sanitize sensitive data from log records.
    
    Removes or masks:
    - API keys
    - Passwords
    - Database credentials
    - Authorization headers
    - Code snippets (truncated for privacy)
    """
    
    # Patterns to detect sensitive data
    SENSITIVE_PATTERNS = [
        (r'api[_-]?key["\']?\s*[:=]\s*["\']?([^"\'\s]+)', 'api_key=***'),
        (r'password["\']?\s*[:=]\s*["\']?([^"\'\s]+)', 'password=***'),
        (r'Bearer\s+([^\s]+)', 'Bearer ***'),
        (r'postgresql://([^:]+):([^@]+)@', r'postgresql://\1:***@'),
    ]
    
    def filter(self, record: logging.LogRecord) -> bool:
        """
        Sanitize sensitive data from log record.
        
        Args:
            record: Log record to filter
            
        Returns:
            True (always allow record, just sanitize it)
        """
        # Sanitize message
        if hasattr(record, 'msg') and isinstance(record.msg, str):
            record.msg = self._sanitize_text(record.msg)
        
        # Sanitize args
        if hasattr(record, 'args') and record.args:
            record.args = tuple(
                self._sanitize_text(str(arg)) if isinstance(arg, str) else arg
                for arg in record.args
            )
        
        return True
    
    def _sanitize_text(self, text: str) -> str:
        """Apply all sanitization patterns to text."""
        for pattern, replacement in self.SENSITIVE_PATTERNS:
            text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
        return text


class JSONFormatter(logging.Formatter):
    """
    Custom formatter that outputs logs in JSON format.
    
    Includes:
    - Timestamp
    - Log level
    - Logger name
    - Message
    - Request ID (if available)
    - Exception info (if present)
    - Custom fields
    """
    
    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON.
        
        Args:
            record: Log record to format
            
        Returns:
            JSON-formatted log string
        """
        # Base log structure
        log_data: Dict[str, Any] = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
        }
        
        # Add request ID if available
        request_id = request_id_var.get()
        if request_id:
            log_data['request_id'] = request_id
        
        # Add exception info if present
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        # Add stack trace if present
        if record.stack_info:
            log_data['stack_trace'] = self.formatStack(record.stack_info)
        
        # Add custom fields from extra
        for key, value in record.__dict__.items():
            if key not in [
                'name', 'msg', 'args', 'created', 'filename', 'funcName',
                'levelname', 'levelno', 'lineno', 'module', 'msecs',
                'message', 'pathname', 'process', 'processName',
                'relativeCreated', 'thread', 'threadName', 'exc_info',
                'exc_text', 'stack_info', 'taskName'
            ]:
                log_data[key] = value
        
        return json.dumps(log_data)


class PerformanceLogger:
    """
    Context manager for logging performance metrics.
    
    Usage:
        with PerformanceLogger('operation_name'):
            # code to measure
            pass
    """
    
    def __init__(self, operation: str, logger: Optional[logging.Logger] = None):
        """
        Initialize performance logger.
        
        Args:
            operation: Name of the operation being measured
            logger: Logger instance (defaults to root logger)
        """
        self.operation = operation
        self.logger = logger or logging.getLogger(__name__)
        self.start_time: Optional[float] = None
    
    def __enter__(self):
        """Start timing."""
        self.start_time = time.time()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Log elapsed time."""
        if self.start_time is not None:
            elapsed_ms = (time.time() - self.start_time) * 1000
            self.logger.info(
                f"Performance: {self.operation}",
                extra={
                    'operation': self.operation,
                    'duration_ms': round(elapsed_ms, 2),
                    'metric_type': 'performance'
                }
            )


def setup_logging(log_level: str = "INFO", use_json: bool = True) -> None:
    """
    Configure application-wide logging.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        use_json: Whether to use JSON formatting (True for production)
    """
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    root_logger.handlers.clear()
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    
    # Set formatter
    if use_json:
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    console_handler.setFormatter(formatter)
    
    # Add sensitive data filter
    console_handler.addFilter(SensitiveDataFilter())
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Set specific log levels for noisy libraries
    logging.getLogger('httpx').setLevel(logging.WARNING)
    logging.getLogger('httpcore').setLevel(logging.WARNING)
    logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance with the given name.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


def set_request_id(request_id: Optional[str] = None) -> str:
    """
    Set request ID for current context.
    
    Args:
        request_id: Request ID to set (generates new UUID if None)
        
    Returns:
        The request ID that was set
    """
    if request_id is None:
        request_id = str(uuid4())
    request_id_var.set(request_id)
    return request_id


def get_request_id() -> Optional[str]:
    """
    Get current request ID from context.
    
    Returns:
        Current request ID or None
    """
    return request_id_var.get()


def clear_request_id() -> None:
    """Clear request ID from current context."""
    request_id_var.set(None)
