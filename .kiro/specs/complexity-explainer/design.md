# Design Document

## Overview

The Complexity Explainer is a full-stack web application that analyzes code snippets and provides intelligent insights. The architecture follows a clean separation of concerns with a React frontend, Python FastAPI backend, PostgreSQL database, and pluggable LLM integration.

The system processes code through a multi-stage pipeline:
1. User submits code via the frontend editor
2. Backend normalizes and analyzes code using heuristic algorithms
3. LLM generates human-readable explanations and suggestions
4. Results are persisted to PostgreSQL and returned to the user

## Architecture

### High-Level Architecture

```
┌─────────────────┐
│   React SPA     │
│  (Vercel)       │
└────────┬────────┘
         │ HTTPS/REST
         ▼
┌─────────────────┐
│  FastAPI        │
│  Backend        │
│  (Docker/K8s)   │
└────┬───────┬────┘
     │       │
     │       └──────────┐
     ▼                  ▼
┌─────────┐      ┌──────────┐
│PostgreSQL│      │   LLM    │
│ Database │      │ Service  │
└──────────┘      └──────────┘
```

### Technology Stack

**Frontend:**
- React 18+ with TypeScript
- TailwindCSS for styling
- Monaco Editor (VS Code editor component)
- Axios for HTTP requests
- React Query for state management

**Backend:**
- Python 3.11+
- FastAPI framework
- SQLAlchemy 2.0 (async)
- Pydantic for validation
- asyncpg for PostgreSQL
- httpx for async HTTP requests

**Database:**
- PostgreSQL 15+
- UUID primary keys
- Timestamp tracking

**LLM Integration:**
- OpenAI API (primary)
- Pluggable adapter pattern for alternative providers

## Components and Interfaces

### Frontend Components

#### 1. CodeEditor Component
```typescript
interface CodeEditorProps {
  value: string;
  language: SupportedLanguage;
  onChange: (value: string) => void;
  onLanguageChange: (lang: SupportedLanguage) => void;
}
```

Responsibilities:
- Render Monaco editor
- Handle syntax highlighting
- Emit change events
- Display character count

#### 2. AnalysisForm Component
```typescript
interface AnalysisFormProps {
  onSubmit: (code: string, language: string) => Promise<void>;
  isLoading: boolean;
}
```

Responsibilities:
- Validate input before submission
- Display loading state
- Handle form submission
- Show validation errors

#### 3. ResultsDisplay Component
```typescript
interface ResultsDisplayProps {
  result: AnalysisResult | null;
  error: string | null;
}

interface AnalysisResult {
  explanation: string;
  score: number;
  risk: 'Low' | 'Medium' | 'High';
  suggestions: string;
  analysisId: string;
}
```

Responsibilities:
- Display all four result sections
- Apply risk-based color coding
- Format suggestions as readable list
- Handle empty/error states

### Backend Components

#### 1. API Layer

**Endpoint: POST /api/analyze**

Request DTO:
```python
class AnalyzeRequest(BaseModel):
    code: str = Field(..., min_length=1, max_length=50000)
    language: Literal["java", "python", "javascript", "csharp", "sql", "yaml"]
```

Response DTO:
```python
class AnalyzeResponse(BaseModel):
    explanation: str
    score: int = Field(..., ge=0, le=100)
    risk: Literal["Low", "Medium", "High"]
    suggestions: str
    analysisId: str
```

**Endpoint: GET /health**

Response:
```python
class HealthResponse(BaseModel):
    status: str
    database: str
    timestamp: datetime
```

#### 2. Complexity Analysis Service

```python
class ComplexityAnalyzer:
    def analyze(self, code: str, language: str) -> ComplexityMetrics
    def calculate_nesting_depth(self, code: str) -> int
    def calculate_branch_count(self, code: str) -> int
    def calculate_cyclomatic_complexity(self, code: str) -> int
    def calculate_lines_of_code(self, code: str) -> int
    def compute_score(self, metrics: ComplexityMetrics) -> int
```

Responsibilities:
- Parse code structure
- Calculate individual metrics
- Combine metrics into final score
- Normalize code before analysis

#### 3. LLM Service

```python
class LLMService(ABC):
    @abstractmethod
    async def generate_explanation(
        self, code: str, language: str
    ) -> LLMResponse

class OpenAIService(LLMService):
    async def generate_explanation(
        self, code: str, language: str
    ) -> LLMResponse
```

Responsibilities:
- Format prompts for LLM
- Make async API calls
- Parse LLM responses
- Handle timeouts and retries
- Extract explanation and suggestions

#### 4. Repository Layer

```python
class AnalysisRepository:
    async def create(self, analysis: AnalysisCreate) -> AnalysisResult
    async def get_by_id(self, analysis_id: UUID) -> AnalysisResult | None
    async def list_recent(self, limit: int) -> list[AnalysisResult]
```

Responsibilities:
- Execute database operations
- Map between domain models and database models
- Handle connection pooling
- Manage transactions

## Data Models

### Database Schema

**Table: analysis_results**

```sql
CREATE TABLE analysis_results (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    language VARCHAR(20) NOT NULL,
    code TEXT NOT NULL,
    score INTEGER NOT NULL CHECK (score >= 0 AND score <= 100),
    risk VARCHAR(10) NOT NULL CHECK (risk IN ('Low', 'Medium', 'High')),
    explanation TEXT NOT NULL,
    suggestions TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT valid_score CHECK (score >= 0 AND score <= 100)
);

CREATE INDEX idx_created_at ON analysis_results(created_at DESC);
CREATE INDEX idx_language ON analysis_results(language);
```

### Domain Models

**ComplexityMetrics:**
```python
@dataclass
class ComplexityMetrics:
    nesting_depth: int
    branch_count: int
    cyclomatic_complexity: int
    lines_of_code: int
    raw_score: float
```

**LLMResponse:**
```python
@dataclass
class LLMResponse:
    explanation: str
    suggestions: list[str]
    raw_response: str
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system—essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

### Property 1: Input validation rejects invalid submissions
*For any* code submission with an empty string or unsupported language, the system should reject the request and return a 400 error with a descriptive message.
**Validates: Requirements 1.2, 1.3**

### Property 2: Complexity score bounds
*For any* code snippet, the calculated complexity score should always be between 0 and 100 inclusive.
**Validates: Requirements 3.1**

### Property 3: Complexity score determinism
*For any* code snippet, analyzing the same code multiple times should produce the same complexity score.
**Validates: Requirements 3.6**

### Property 4: Risk classification consistency
*For any* complexity score, the risk level should be: Low when score is 0-33, Medium when score is 34-66, and High when score is 67-100.
**Validates: Requirements 4.1, 4.2, 4.3**

### Property 5: LLM prompt structure
*For any* code snippet and language, the constructed LLM prompt should include both the language identifier and the complete code snippet.
**Validates: Requirements 5.2**

### Property 6: Refactoring suggestions presence
*For any* successful LLM response, the system should extract at least one refactoring suggestion or indicate that the code is well-structured.
**Validates: Requirements 6.2**

### Property 7: Database persistence completeness
*For any* successful analysis, the persisted record should contain all required fields: id, language, code, score, risk, explanation, suggestions, and created_at.
**Validates: Requirements 7.2, 7.3, 7.4**

### Property 8: Async operation timeout
*For any* LLM request that exceeds 30 seconds, the system should terminate the request and return a timeout error.
**Validates: Requirements 8.4**

### Property 9: Error response structure
*For any* error condition, the system should return an appropriate HTTP status code (400, 500, 503) with a user-friendly error message.
**Validates: Requirements 9.1, 9.2, 9.3**

### Property 10: Configuration validation
*For any* missing required environment variable, the system should fail to start and log a clear error message identifying the missing variable.
**Validates: Requirements 10.4**

## Error Handling

### Error Categories

**1. Validation Errors (400)**
- Empty code submission
- Invalid language selection
- Code exceeds maximum length
- Malformed request body

**2. Service Errors (503)**
- LLM service unavailable
- LLM API rate limit exceeded
- LLM timeout

**3. Server Errors (500)**
- Database connection failure
- Unexpected exceptions
- Configuration errors

### Error Response Format

```python
class ErrorResponse(BaseModel):
    error: str
    message: str
    details: dict | None = None
    timestamp: datetime
```

### Logging Strategy

- Use structured logging (JSON format)
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Include request IDs for tracing
- Sanitize sensitive data (API keys, full code in production)
- Log all errors with stack traces
- Log performance metrics (response times, LLM latency)

## Testing Strategy

### Unit Testing

**Complexity Analyzer Tests:**
- Test nesting depth calculation with various code structures
- Test branch counting for if/else, switch, ternary operators
- Test cyclomatic complexity for different control flows
- Test lines of code counting (excluding comments and blank lines)
- Test score normalization edge cases (0, 100, boundary values)

**API Layer Tests:**
- Test request validation with valid and invalid inputs
- Test response serialization
- Test error handling for each error type
- Test async endpoint behavior

**Repository Tests:**
- Test CRUD operations with in-memory database
- Test UUID generation
- Test timestamp recording
- Test query filtering and ordering

### Property-Based Testing

The system will use **Hypothesis** (Python property-based testing library) for generating random test inputs and verifying universal properties.

**Configuration:**
- Minimum 100 iterations per property test
- Each property test tagged with format: `**Feature: complexity-explainer, Property {N}: {description}**`
- Custom generators for code snippets, languages, and complexity scores

**Property Test Examples:**

1. **Score Bounds Property**: Generate random code snippets and verify score is always 0-100
2. **Determinism Property**: Generate random code, analyze twice, verify identical scores
3. **Risk Classification Property**: Generate random scores, verify correct risk mapping
4. **Validation Property**: Generate invalid inputs (empty strings, bad languages), verify rejection

### Integration Testing

- Test full analysis flow from API to database
- Test LLM integration with mock responses
- Test error propagation through layers
- Test database transaction rollback on errors

### End-to-End Testing

- Test complete user workflow: submit code → receive results
- Test error scenarios: LLM failure, database unavailable
- Test concurrent requests
- Test large code snippets (performance)

## Deployment Architecture

### Frontend Deployment (Vercel)

```
Build Command: npm run build
Output Directory: dist
Environment Variables:
  - VITE_API_URL: Backend API endpoint
```

### Backend Deployment (Docker)

**Dockerfile Structure:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Environment Variables:**
- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key
- `LLM_TIMEOUT`: Timeout for LLM requests (default: 30)
- `LOG_LEVEL`: Logging level (default: INFO)
- `CORS_ORIGINS`: Allowed CORS origins

### Database Deployment

- Use managed PostgreSQL service (AWS RDS, Google Cloud SQL, or Azure Database)
- Enable automated backups
- Configure connection pooling (max 20 connections)
- Set up read replicas for scaling (future)

### Health Checks

**Kubernetes Liveness Probe:**
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 30
  periodSeconds: 10
```

**Kubernetes Readiness Probe:**
```yaml
readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 5
```

## Security Considerations

1. **API Security:**
   - Rate limiting (100 requests per minute per IP)
   - Request size limits (50KB max)
   - CORS configuration for frontend origin only

2. **Data Security:**
   - No PII storage
   - Code snippets stored temporarily (consider retention policy)
   - Database credentials in environment variables only

3. **LLM Security:**
   - API keys in environment variables
   - Timeout protection against hanging requests
   - Input sanitization before sending to LLM

## Performance Targets

- API response time: < 2 seconds (excluding LLM)
- LLM response time: < 10 seconds (typical)
- Complexity calculation: < 100ms for 1000 lines
- Database query time: < 50ms
- Frontend initial load: < 2 seconds
- Concurrent requests: Support 100 simultaneous analyses

## Future Enhancements

1. User authentication and history
2. Batch analysis for multiple files
3. Code comparison (before/after refactoring)
4. Custom complexity rules
5. Integration with GitHub/GitLab
6. Real-time collaboration
7. Export results as PDF/Markdown
8. Support for more languages
