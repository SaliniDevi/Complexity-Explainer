import React, { useState } from 'react';
import { SupportedLanguage } from '../types';

interface AnalysisFormProps {
  code: string;
  language: SupportedLanguage;
  onSubmit: (code: string, language: SupportedLanguage) => Promise<void>;
  isLoading: boolean;
}

interface ValidationError {
  field: string;
  message: string;
}

/**
 * AnalysisForm component with validation and submission
 * Requirements: 1.2, 1.3, 1.4
 */
export function AnalysisForm({ code, language, onSubmit, isLoading }: AnalysisFormProps) {
  const [validationErrors, setValidationErrors] = useState<ValidationError[]>([]);

  /**
   * Validate form inputs before submission
   * Requirements: 1.2, 1.3
   */
  const validateForm = (): boolean => {
    const errors: ValidationError[] = [];

    // Validate code is not empty
    if (!code || code.trim().length === 0) {
      errors.push({
        field: 'code',
        message: 'Code snippet cannot be empty. Please enter some code to analyze.',
      });
    }

    // Validate language is supported
    const supportedLanguages: SupportedLanguage[] = [
      'java',
      'python',
      'javascript',
      'csharp',
      'sql',
      'yaml',
    ];

    if (!supportedLanguages.includes(language)) {
      errors.push({
        field: 'language',
        message: 'Please select a valid programming language.',
      });
    }

    setValidationErrors(errors);
    return errors.length === 0;
  };

  /**
   * Handle form submission with validation
   * Requirements: 1.4
   */
  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault();

    // Clear previous validation errors
    setValidationErrors([]);

    // Validate form
    if (!validateForm()) {
      return;
    }

    // Submit the form
    try {
      await onSubmit(code, language);
    } catch (error) {
      // Error handling is done by parent component
      console.error('Form submission error:', error);
    }
  };

  return (
    <form onSubmit={handleSubmit} noValidate>
      {/* Validation Errors Display */}
      {validationErrors.length > 0 && (
        <div 
          className="mb-4 p-4 bg-red-50 border border-red-200 rounded-md shadow-sm animate-fade-in"
          role="alert"
          aria-live="assertive"
        >
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg
                className="h-5 w-5 text-red-400"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 20 20"
                fill="currentColor"
                aria-hidden="true"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z"
                  clipRule="evenodd"
                />
              </svg>
            </div>
            <div className="ml-3">
              <h3 className="text-sm font-medium text-red-800">
                {validationErrors.length === 1
                  ? 'There is 1 validation error:'
                  : `There are ${validationErrors.length} validation errors:`}
              </h3>
              <ul className="mt-2 text-sm text-red-700 list-disc list-inside space-y-1">
                {validationErrors.map((error, index) => (
                  <li key={index}>{error.message}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Analyze Button */}
      <button
        type="submit"
        disabled={isLoading}
        className={`
          w-full px-6 py-3 text-base font-semibold text-white rounded-md shadow-md
          transition-all duration-200 ease-in-out transform
          focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500
          ${
            isLoading
              ? 'bg-blue-400 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700 hover:shadow-lg hover:-translate-y-0.5 active:bg-blue-800 active:translate-y-0'
          }
        `}
        aria-busy={isLoading}
        aria-label={isLoading ? 'Analyzing code, please wait' : 'Analyze code'}
      >
        {isLoading ? (
          <span className="flex items-center justify-center">
            {/* Loading Spinner */}
            <svg
              className="animate-spin -ml-1 mr-3 h-5 w-5 text-white"
              xmlns="http://www.w3.org/2000/svg"
              fill="none"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <circle
                className="opacity-25"
                cx="12"
                cy="12"
                r="10"
                stroke="currentColor"
                strokeWidth="4"
              />
              <path
                className="opacity-75"
                fill="currentColor"
                d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
              />
            </svg>
            Analyzing Code...
          </span>
        ) : (
          <span className="flex items-center justify-center">
            <svg 
              className="w-5 h-5 mr-2" 
              xmlns="http://www.w3.org/2000/svg" 
              fill="none" 
              viewBox="0 0 24 24" 
              stroke="currentColor"
              aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            Analyze Code
          </span>
        )}
      </button>

      {/* Loading State Helper Text */}
      {isLoading && (
        <p 
          className="mt-3 text-sm text-gray-600 text-center animate-pulse"
          role="status"
          aria-live="polite"
        >
          This may take a few seconds. Please wait...
        </p>
      )}
    </form>
  );
}
