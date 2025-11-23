/**
 * Supported programming languages for code analysis
 * Requirements: 1.1, 1.3
 */
export type SupportedLanguage = 
  | 'java'
  | 'python'
  | 'javascript'
  | 'csharp'
  | 'sql'
  | 'yaml';

/**
 * Risk level classification based on complexity score
 * Requirements: 4.1, 4.2, 4.3
 */
export type RiskLevel = 'Low' | 'Medium' | 'High';

/**
 * Request payload for code analysis
 * Requirements: 1.1, 1.2, 1.3
 */
export interface AnalyzeRequest {
  code: string;
  language: SupportedLanguage;
}

/**
 * Complete analysis result returned from the backend
 * Requirements: 1.5
 */
export interface AnalysisResult {
  explanation: string;
  score: number;
  risk: RiskLevel;
  suggestions: string;
  analysisId: string;
}

/**
 * Error response structure from the backend
 * Requirements: 9.1, 9.2, 9.3, 9.5
 */
export interface ErrorResponse {
  error: string;
  message: string;
  details?: Record<string, any> | null;
  timestamp: string;
}

/**
 * API response wrapper for analysis endpoint
 */
export interface AnalyzeResponse extends AnalysisResult {}
