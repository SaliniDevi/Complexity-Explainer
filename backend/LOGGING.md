# Logging and Monitoring

This document describes the logging and monitoring system implemented in the Complexity Explainer backend.

## Overview

The application uses a structured logging system with the following features:

- **JSON-formatted logs** for easy parsing and analysis
- **Request ID tracking** for distributed tracing
- **Performance metrics** logging for operation timing
- **Sensitive data sanitization** to protect API keys and passwords
- **Context-aware logging** with automatic request correlation

## Architecture

### Components

1. **logging_config.py**: Core logging configuration module
   - `JSONFormatter`: Formats logs as JSON
   - `SensitiveDataFilter`: Sanitizes sensitive data
   - `PerformanceLogger`: Context manager for timing operations
   - `setup_logging()`: Configures application-wide logging

2. **middleware.py**: Request logging middleware
   - `RequestLoggingMiddleware`: Logs all HTTP requests/responses
   - Adds request ID to all logs and response headers
   - Tracks request duration

3. **Integration**: All application modules use the logging system
   - `main.py`: API endpoints with structured logging
   - `llm_service.py`: LLM service operations
   - `repository.py`: Database operations

## Configuration

### Environment Variables

```bash
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR, CRITICAL
```

### Setup

The logging system is initialized in `main.py`:

```python
from app.logging_config import setup_logging, get_logger

settings = get_settings()
setup_logging(log_level=settings.log_level, use_json=True)
logger = get_logger(__name__)
```

## Log Format

### JSON Structure

All logs are output in JSON format:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "level": "INFO",
  "logger": "app.main",
  "message": "Analysis completed successfully",
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "analysis_id": "abc123",
  "event": "analysis_completed"
}
```

### Standard Fields

- `timestamp`: ISO 8601 UTC timestamp
- `level`: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
- `logger`: Logger name (module path)
- `message`: Human-readable message
- `request_id`: Unique request identifier (when available)

### Custom Fields

Additional fields can be added via the `extra` parameter:

```python
logger.info(
    "Operation completed",
    extra={
        'operation': 'complexity_analysis',
        'duration_ms': 123.45,
        'score': 42
    }
)
```

## Request Tracking

### Request ID

Every HTTP request is assigned a unique request ID:

- Generated automatically by middleware
- Can be provided by client via `X-Request-ID` header
- Included in all logs during request processing
- Returned in response via `X-Request-ID` header

### Usage

```python
from app.logging_config import set_request_id, get_request_id

# Set request ID
request_id = set_request_id("custom-id")

# Get current request ID
current_id = get_request_id()

# Clear request ID
clear_request_id()
```

## Performance Logging

### PerformanceLogger

Use the `PerformanceLogger` context manager to measure operation duration:

```python
from app.logging_config import PerformanceLogger

with PerformanceLogger('database_query', logger):
    result = await db.execute(query)
```

This logs:

```json
{
  "timestamp": "2024-01-15T10:30:45.123456Z",
  "level": "INFO",
  "message": "Performance: database_query",
  "operation": "database_query",
  "duration_ms": 45.23,
  "metric_type": "performance"
}
```

## Sensitive Data Protection

### Automatic Sanitization

The `SensitiveDataFilter` automatically masks sensitive data:

- API keys: `api_key=sk-123` → `api_key=***`
- Passwords: `password=secret` → `password=***`
- Bearer tokens: `Bearer sk-123` → `Bearer ***`
- Database URLs: `postgresql://user:pass@host` → `postgresql://user:***@host`

### Example

```python
logger.info("Connecting with api_key=sk-1234567890")
# Logged as: "Connecting with api_key=***"
```

## Event Types

### Standard Events

The application uses standardized event types for filtering and analysis:

#### Request Events
- `request_started`: HTTP request received
- `request_completed`: HTTP request completed successfully
- `request_failed`: HTTP request failed with error

#### Analysis Events
- `analysis_started`: Code analysis initiated
- `complexity_calculated`: Complexity metrics computed
- `risk_classified`: Risk level determined
- `llm_completed`: LLM explanation generated
- `database_persisted`: Results saved to database
- `analysis_completed`: Full analysis finished
- `analysis_failed`: Analysis failed

#### Service Events
- `llm_request_started`: LLM API request sent
- `llm_response_received`: LLM API response received
- `llm_timeout`: LLM request timed out
- `llm_api_error`: LLM API returned error
- `llm_service_failed`: LLM service failure

#### Database Events
- `repository_create`: Database record created
- `repository_get`: Database record retrieved
- `repository_list`: Database records listed
- `repository_create_failed`: Database create failed
- `repository_get_failed`: Database get failed
- `repository_list_failed`: Database list failed

#### System Events
- `startup`: Application started
- `shutdown`: Application shutting down
- `health_check`: Health check performed

## Usage Examples

### Basic Logging

```python
from app.logging_config import get_logger

logger = get_logger(__name__)

# Simple message
logger.info("Processing request")

# With context
logger.info(
    "User action completed",
    extra={
        'user_id': 'user-123',
        'action': 'submit_code',
        'event': 'user_action'
    }
)
```

### Error Logging

```python
try:
    result = await risky_operation()
except Exception as e:
    logger.error(
        "Operation failed",
        extra={
            'operation': 'risky_operation',
            'event': 'operation_failed'
        },
        exc_info=True  # Include stack trace
    )
```

### Performance Tracking

```python
from app.logging_config import PerformanceLogger

# Measure single operation
with PerformanceLogger('llm_generation', logger):
    response = await llm_service.generate_explanation(code, language)

# Measure multiple operations
with PerformanceLogger('full_analysis', logger):
    metrics = analyzer.analyze(code)
    risk = classify_risk(metrics.score)
    llm_response = await llm_service.generate_explanation(code, language)
```

## Log Analysis

### Querying Logs

Since logs are in JSON format, they can be easily parsed and analyzed:

```bash
# Filter by event type
cat app.log | jq 'select(.event == "analysis_completed")'

# Calculate average duration
cat app.log | jq 'select(.metric_type == "performance") | .duration_ms' | jq -s 'add/length'

# Find errors for specific request
cat app.log | jq 'select(.request_id == "abc-123" and .level == "ERROR")'

# Count events by type
cat app.log | jq -r '.event' | sort | uniq -c
```

### Monitoring Metrics

Key metrics to monitor:

1. **Request Duration**: `duration_ms` in request_completed events
2. **LLM Latency**: `duration_ms` in llm_generation performance logs
3. **Database Latency**: `duration_ms` in database_persist performance logs
4. **Error Rate**: Count of ERROR level logs
5. **Timeout Rate**: Count of llm_timeout events

## Integration with Monitoring Tools

### Structured Logging Benefits

The JSON format enables easy integration with:

- **ELK Stack** (Elasticsearch, Logstash, Kibana)
- **Splunk**
- **Datadog**
- **CloudWatch Logs Insights**
- **Grafana Loki**

### Example: CloudWatch Logs Insights Query

```sql
fields @timestamp, message, event, duration_ms, request_id
| filter event = "analysis_completed"
| stats avg(duration_ms) as avg_duration by bin(5m)
```

## Best Practices

1. **Use appropriate log levels**:
   - DEBUG: Detailed diagnostic information
   - INFO: General informational messages
   - WARNING: Warning messages for potentially harmful situations
   - ERROR: Error messages for failures
   - CRITICAL: Critical errors that may cause system failure

2. **Include context**: Always add relevant context via `extra` parameter

3. **Use event types**: Standardize event names for easier filtering

4. **Avoid logging sensitive data**: The filter helps, but be mindful

5. **Log performance metrics**: Use PerformanceLogger for timing

6. **Include request IDs**: Helps trace requests across services

7. **Log errors with stack traces**: Use `exc_info=True` for exceptions

## Testing

Run logging tests:

```bash
pytest tests/test_logging.py -v
```

## Troubleshooting

### Logs not appearing

Check log level configuration:
```python
from app.config import get_settings
settings = get_settings()
print(f"Log level: {settings.log_level}")
```

### Request ID not in logs

Ensure middleware is properly configured in `main.py`:
```python
app.add_middleware(RequestLoggingMiddleware)
```

### Sensitive data in logs

Verify the filter is active and patterns are correct in `logging_config.py`.

## Future Enhancements

- [ ] Add log rotation for file-based logging
- [ ] Implement log sampling for high-volume endpoints
- [ ] Add distributed tracing with OpenTelemetry
- [ ] Create dashboard templates for common monitoring tools
- [ ] Add alerting rules for critical errors
