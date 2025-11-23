import React from 'react';
import { AnalysisResult, RiskLevel } from '../types';

interface ResultsDisplayProps {
  result: AnalysisResult | null;
  error: string | null;
}

/**
 * Get color classes for risk level
 * Requirements: 4.4
 */
const getRiskColorClasses = (risk: RiskLevel): { bg: string; text: string; border: string } => {
  switch (risk) {
    case 'Low':
      return {
        bg: 'bg-green-50',
        text: 'text-green-800',
        border: 'border-green-200',
      };
    case 'Medium':
      return {
        bg: 'bg-yellow-50',
        text: 'text-yellow-800',
        border: 'border-yellow-200',
      };
    case 'High':
      return {
        bg: 'bg-red-50',
        text: 'text-red-800',
        border: 'border-red-200',
      };
  }
};

/**
 * Get visual indicator for complexity score
 * Requirements: 1.5
 */
const getScoreIndicator = (score: number): { color: string; width: string } => {
  let color = 'bg-green-500';
  if (score >= 67) {
    color = 'bg-red-500';
  } else if (score >= 34) {
    color = 'bg-yellow-500';
  }

  return {
    color,
    width: `${score}%`,
  };
};

/**
 * ResultsDisplay component
 * Displays analysis results with all sections
 * Requirements: 1.5, 4.4, 6.3
 */
export function ResultsDisplay({ result, error }: ResultsDisplayProps) {
  // Handle error state
  if (error) {
    return (
      <div 
        className="animate-fade-in p-6 bg-red-50 border border-red-200 rounded-lg shadow-sm"
        role="alert"
        aria-live="assertive"
      >
        <div className="flex items-start">
          <div className="flex-shrink-0">
            <svg
              className="h-6 w-6 text-red-400"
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
            <h3 className="text-lg font-medium text-red-800">Analysis Error</h3>
            <p className="mt-2 text-sm text-red-700">{error}</p>
          </div>
        </div>
      </div>
    );
  }

  // Handle empty/null state
  if (!result) {
    return (
      <div 
        className="p-8 bg-gray-50 border-2 border-dashed border-gray-300 rounded-lg text-center transition-all duration-200 hover:border-gray-400"
        role="status"
        aria-label="Awaiting analysis"
      >
        <svg
          className="mx-auto h-12 w-12 text-gray-400 animate-pulse-slow"
          xmlns="http://www.w3.org/2000/svg"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
          />
        </svg>
        <h3 className="mt-4 text-lg font-medium text-gray-900">No Analysis Yet</h3>
        <p className="mt-2 text-sm text-gray-600">
          Submit your code above to receive a detailed complexity analysis.
        </p>
      </div>
    );
  }

  // Display results
  const riskColors = getRiskColorClasses(result.risk);
  const scoreIndicator = getScoreIndicator(result.score);

  return (
    <div className="space-y-6 animate-slide-up" role="region" aria-label="Analysis results">
      {/* Analysis ID (subtle) */}
      <div className="text-xs text-gray-500 text-right" aria-label={`Analysis ID: ${result.analysisId}`}>
        Analysis ID: {result.analysisId}
      </div>

      {/* Complexity Score Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow duration-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <svg 
            className="w-5 h-5 mr-2 text-blue-600" 
            xmlns="http://www.w3.org/2000/svg" 
            fill="none" 
            viewBox="0 0 24 24" 
            stroke="currentColor"
            aria-hidden="true"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
          </svg>
          Complexity Score
        </h3>
        <div className="flex items-center justify-between mb-2">
          <span className="text-4xl font-bold text-gray-900 tabular-nums" aria-label={`Complexity score: ${result.score} out of 100`}>
            {result.score}
          </span>
          <span className="text-sm text-gray-600">out of 100</span>
        </div>
        {/* Visual indicator bar */}
        <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden shadow-inner">
          <div
            className={`h-full ${scoreIndicator.color} transition-all duration-700 ease-out`}
            style={{ width: scoreIndicator.width }}
            role="progressbar"
            aria-valuenow={result.score}
            aria-valuemin={0}
            aria-valuemax={100}
            aria-label={`Complexity level: ${result.score}%`}
          />
        </div>
      </div>

      {/* Risk Level Section */}
      <div className={`border rounded-lg p-6 shadow-sm hover:shadow-md transition-all duration-200 ${riskColors.bg} ${riskColors.border}`}>
        <h3 className="text-lg font-semibold text-gray-900 mb-3 flex items-center">
          <svg 
            className="w-5 h-5 mr-2 text-gray-700" 
            xmlns="http://www.w3.org/2000/svg" 
            fill="none" 
            viewBox="0 0 24 24" 
            stroke="currentColor"
            aria-hidden="true"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
          </svg>
          Risk Level
        </h3>
        <div className="flex items-center flex-wrap gap-3">
          <span 
            className={`inline-flex items-center px-4 py-2 rounded-full text-lg font-bold ${riskColors.text} ${riskColors.bg} border-2 ${riskColors.border} shadow-sm animate-scale-in`}
            role="status"
            aria-label={`Risk level: ${result.risk}`}
          >
            {result.risk}
          </span>
          <span className="text-sm text-gray-700 flex-1 min-w-[200px]">
            {result.risk === 'Low' && 'This code has low complexity and is easy to maintain.'}
            {result.risk === 'Medium' && 'This code has moderate complexity. Consider refactoring.'}
            {result.risk === 'High' && 'This code has high complexity and may be difficult to maintain.'}
          </span>
        </div>
      </div>

      {/* Plain-English Explanation Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow duration-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <svg 
            className="w-5 h-5 mr-2 text-blue-600" 
            xmlns="http://www.w3.org/2000/svg" 
            fill="none" 
            viewBox="0 0 24 24" 
            stroke="currentColor"
            aria-hidden="true"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          Explanation
        </h3>
        <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap leading-relaxed">
          {result.explanation}
        </div>
      </div>

      {/* Refactoring Suggestions Section */}
      <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow duration-200">
        <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
          <svg 
            className="w-5 h-5 mr-2 text-blue-600" 
            xmlns="http://www.w3.org/2000/svg" 
            fill="none" 
            viewBox="0 0 24 24" 
            stroke="currentColor"
            aria-hidden="true"
          >
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
          </svg>
          Refactoring Suggestions
        </h3>
        <div className="prose prose-sm max-w-none text-gray-700">
          {formatSuggestions(result.suggestions)}
        </div>
      </div>
    </div>
  );
}

/**
 * Format suggestions as a readable list
 * Requirements: 6.3
 */
function formatSuggestions(suggestions: string): React.ReactNode {
  // If suggestions indicate code is well-structured
  if (
    suggestions.toLowerCase().includes('well-structured') ||
    suggestions.toLowerCase().includes('no suggestions') ||
    suggestions.toLowerCase().includes('already good')
  ) {
    return (
      <div className="flex items-start p-4 bg-green-50 border border-green-200 rounded-md">
        <svg
          className="h-5 w-5 text-green-500 mt-0.5 mr-3 flex-shrink-0"
          xmlns="http://www.w3.org/2000/svg"
          viewBox="0 0 20 20"
          fill="currentColor"
        >
          <path
            fillRule="evenodd"
            d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
            clipRule="evenodd"
          />
        </svg>
        <p className="text-sm text-green-800">{suggestions}</p>
      </div>
    );
  }

  // Try to parse as a list (numbered or bulleted)
  const lines = suggestions.split('\n').filter(line => line.trim());
  
  // Check if it looks like a list
  const isList = lines.some(line => 
    /^\d+[\.\)]\s/.test(line.trim()) || // numbered: "1. " or "1) "
    /^[-*•]\s/.test(line.trim())         // bulleted: "- " or "* " or "• "
  );

  if (isList) {
    return (
      <ul className="space-y-3">
        {lines.map((line, index) => {
          // Remove list markers
          const cleanedLine = line.trim().replace(/^(\d+[\.\)]|[-*•])\s*/, '');
          return (
            <li key={index} className="flex items-start">
              <svg
                className="h-5 w-5 text-blue-500 mt-0.5 mr-3 flex-shrink-0"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 20 20"
                fill="currentColor"
              >
                <path
                  fillRule="evenodd"
                  d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-8.707l-3 3a1 1 0 01-1.414 0l-1.5-1.5a1 1 0 011.414-1.414L9.5 10.086l2.293-2.293a1 1 0 011.414 1.414z"
                  clipRule="evenodd"
                />
              </svg>
              <span className="text-sm">{cleanedLine}</span>
            </li>
          );
        })}
      </ul>
    );
  }

  // Otherwise, display as plain text with paragraphs
  return (
    <div className="space-y-3">
      {lines.map((line, index) => (
        <p key={index} className="text-sm">
          {line}
        </p>
      ))}
    </div>
  );
}
