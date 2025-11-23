"""
Tests for logging configuration and functionality.
"""

import json
import logging
from io import StringIO

import pytest

from app.logging_config import (
    setup_logging,
    get_logger,
    set_request_id,
    get_request_id,
    clear_request_id,
    PerformanceLogger,
    SensitiveDataFilter,
    JSONFormatter
)


def test_request_id_context():
    """Test request ID context management."""
    # Initially no request ID
    assert get_request_id() is None
    
    # Set request ID
    request_id = set_request_id("test-123")
    assert request_id == "test-123"
    assert get_request_id() == "test-123"
    
    # Clear request ID
    clear_request_id()
    assert get_request_id() is None


def test_request_id_auto_generation():
    """Test automatic request ID generation."""
    request_id = set_request_id()
    assert request_id is not None
    assert len(request_id) > 0
    assert get_request_id() == request_id
    clear_request_id()


def test_sensitive_data_filter():
    """Test sensitive data sanitization."""
    filter_obj = SensitiveDataFilter()
    
    # Create a log record with sensitive data
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="api_key=sk-1234567890 password=secret123",
        args=(),
        exc_info=None
    )
    
    # Apply filter
    filter_obj.filter(record)
    
    # Check that sensitive data is masked
    assert "sk-1234567890" not in record.msg
    assert "secret123" not in record.msg
    assert "api_key=***" in record.msg
    assert "password=***" in record.msg


def test_sensitive_data_filter_bearer_token():
    """Test Bearer token sanitization."""
    filter_obj = SensitiveDataFilter()
    
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Authorization: Bearer sk-abc123xyz",
        args=(),
        exc_info=None
    )
    
    filter_obj.filter(record)
    
    assert "sk-abc123xyz" not in record.msg
    assert "Bearer ***" in record.msg


def test_sensitive_data_filter_database_url():
    """Test database URL password sanitization."""
    filter_obj = SensitiveDataFilter()
    
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="postgresql://user:mypassword@localhost/db",
        args=(),
        exc_info=None
    )
    
    filter_obj.filter(record)
    
    assert "mypassword" not in record.msg
    assert "postgresql://user:***@" in record.msg


def test_json_formatter():
    """Test JSON log formatting."""
    formatter = JSONFormatter()
    
    # Create a log record
    record = logging.LogRecord(
        name="test.logger",
        level=logging.INFO,
        pathname="test.py",
        lineno=42,
        msg="Test message",
        args=(),
        exc_info=None
    )
    
    # Format the record
    formatted = formatter.format(record)
    
    # Parse JSON
    log_data = json.loads(formatted)
    
    # Verify structure
    assert "timestamp" in log_data
    assert log_data["level"] == "INFO"
    assert log_data["logger"] == "test.logger"
    assert log_data["message"] == "Test message"


def test_json_formatter_with_request_id():
    """Test JSON formatter includes request ID."""
    formatter = JSONFormatter()
    
    # Set request ID
    set_request_id("req-123")
    
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Test with request ID",
        args=(),
        exc_info=None
    )
    
    formatted = formatter.format(record)
    log_data = json.loads(formatted)
    
    assert log_data["request_id"] == "req-123"
    
    clear_request_id()


def test_json_formatter_with_extra_fields():
    """Test JSON formatter includes extra fields."""
    formatter = JSONFormatter()
    
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname="",
        lineno=0,
        msg="Test with extras",
        args=(),
        exc_info=None
    )
    
    # Add extra fields
    record.user_id = "user-123"
    record.operation = "test_op"
    
    formatted = formatter.format(record)
    log_data = json.loads(formatted)
    
    assert log_data["user_id"] == "user-123"
    assert log_data["operation"] == "test_op"


def test_performance_logger():
    """Test performance logging context manager."""
    # Capture log output
    stream = StringIO()
    handler = logging.StreamHandler(stream)
    handler.setFormatter(JSONFormatter())
    
    logger = logging.getLogger("test_perf")
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    
    # Use performance logger
    with PerformanceLogger("test_operation", logger):
        pass  # Simulate some work
    
    # Check log output
    output = stream.getvalue()
    assert "test_operation" in output
    assert "duration_ms" in output
    
    # Parse JSON to verify structure
    log_data = json.loads(output)
    assert log_data["operation"] == "test_operation"
    assert "duration_ms" in log_data
    assert log_data["metric_type"] == "performance"


def test_setup_logging_json_format():
    """Test logging setup with JSON format."""
    setup_logging(log_level="INFO", use_json=True)
    
    logger = get_logger("test")
    assert logger.level == logging.INFO or logger.getEffectiveLevel() == logging.INFO


def test_setup_logging_text_format():
    """Test logging setup with text format."""
    setup_logging(log_level="DEBUG", use_json=False)
    
    logger = get_logger("test")
    assert logger.level == logging.DEBUG or logger.getEffectiveLevel() == logging.DEBUG


def test_get_logger():
    """Test logger retrieval."""
    logger = get_logger("test.module")
    assert logger.name == "test.module"
    assert isinstance(logger, logging.Logger)
