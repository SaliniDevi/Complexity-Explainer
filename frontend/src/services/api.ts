/**
 * API Service Layer
 * Handles all HTTP communication with the backend
 * Requirements: 8.1
 */

import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig, AxiosResponse } from 'axios';
import { AnalyzeRequest, AnalyzeResponse, ErrorResponse } from '../types';
import { config } from '../config/env';

/**
 * Custom error class for API errors
 */
export class ApiError extends Error {
  constructor(
    message: string,
    public statusCode?: number,
    public details?: Record<string, any>
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

/**
 * Create axios instance with base URL from environment
 * Requirements: 10.1
 */
const createApiClient = (): AxiosInstance => {
  const client = axios.create({
    baseURL: config.apiUrl,
    timeout: 35000, // 35 seconds (slightly more than backend's 30s LLM timeout)
    headers: {
      'Content-Type': 'application/json',
    },
  });

  // Request interceptor for logging and potential auth
  client.interceptors.request.use(
    (config: InternalAxiosRequestConfig) => {
      // Log request in development
      if (import.meta.env.DEV) {
        console.log(`[API Request] ${config.method?.toUpperCase()} ${config.url}`);
      }
      return config;
    },
    (error: AxiosError) => {
      console.error('[API Request Error]', error);
      return Promise.reject(error);
    }
  );

  // Response interceptor for error handling
  client.interceptors.response.use(
    (response: AxiosResponse) => {
      // Log response in development
      if (import.meta.env.DEV) {
        console.log(`[API Response] ${response.status} ${response.config.url}`);
      }
      return response;
    },
    (error: AxiosError<ErrorResponse>) => {
      // Handle different error scenarios
      if (error.response) {
        // Server responded with error status
        const errorData = error.response.data;
        const message = errorData?.message || 'An error occurred';
        const statusCode = error.response.status;
        const details = errorData?.details;

        console.error(`[API Error] ${statusCode}: ${message}`);

        throw new ApiError(message, statusCode, details);
      } else if (error.request) {
        // Request made but no response received
        console.error('[API Error] No response received from server');
        throw new ApiError(
          'Unable to connect to the server. Please check your connection.',
          0
        );
      } else {
        // Error in request setup
        console.error('[API Error] Request setup failed:', error.message);
        throw new ApiError('Failed to make request: ' + error.message);
      }
    }
  );

  return client;
};

// Create singleton instance
const apiClient = createApiClient();

/**
 * Analyze code snippet
 * Requirements: 1.1, 1.4, 8.1, 9.5
 * 
 * @param request - Code and language to analyze
 * @returns Analysis result with explanation, score, risk, and suggestions
 * @throws ApiError with appropriate status code and message
 */
export const analyzeCode = async (
  request: AnalyzeRequest
): Promise<AnalyzeResponse> => {
  try {
    const response = await apiClient.post<AnalyzeResponse>(
      '/api/analyze',
      request
    );
    return response.data;
  } catch (error) {
    // Re-throw ApiError as-is, wrap other errors
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Unexpected error during code analysis');
  }
};

/**
 * Check API health status
 * Requirements: 11.4
 * 
 * @returns Health status information
 */
export const checkHealth = async (): Promise<{
  status: string;
  database: string;
  timestamp: string;
}> => {
  try {
    const response = await apiClient.get('/health');
    return response.data;
  } catch (error) {
    if (error instanceof ApiError) {
      throw error;
    }
    throw new ApiError('Failed to check API health');
  }
};

// Export the client for advanced usage if needed
export { apiClient };
