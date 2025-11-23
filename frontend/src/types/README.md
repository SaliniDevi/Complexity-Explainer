# TypeScript Types

This directory contains all TypeScript type definitions and interfaces used throughout the frontend application.

## Files

### `index.ts`
Core type definitions for the Complexity Explainer application.

#### Types

- **`SupportedLanguage`**: Union type of supported programming languages (java, python, javascript, csharp, sql, yaml)
- **`RiskLevel`**: Union type for risk classification (Low, Medium, High)

#### Interfaces

- **`AnalyzeRequest`**: Request payload for the `/api/analyze` endpoint
  - `code`: The code snippet to analyze
  - `language`: The programming language of the code

- **`AnalysisResult`**: Complete analysis result from the backend
  - `explanation`: Plain-English explanation of the code
  - `score`: Complexity score (0-100)
  - `risk`: Risk level classification
  - `suggestions`: Refactoring suggestions
  - `analysisId`: Unique identifier for the analysis

- **`ErrorResponse`**: Error response structure from the backend
  - `error`: Error type/category
  - `message`: User-friendly error message
  - `details`: Optional additional error details
  - `timestamp`: ISO timestamp of when the error occurred

## Usage

```typescript
import type { SupportedLanguage, AnalysisResult, AnalyzeRequest, ErrorResponse } from '@/types';

// Example: Type a component prop
interface CodeEditorProps {
  language: SupportedLanguage;
  onChange: (code: string) => void;
}

// Example: Type an API response
const result: AnalysisResult = await analyzeCode(request);
```
