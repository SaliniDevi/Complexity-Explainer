import React, { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { CodeEditor, AnalysisForm, ResultsDisplay } from './components';
import { analyzeCode, ApiError } from './services/api';
import { SupportedLanguage, AnalysisResult } from './types';

/**
 * Main App component
 * Wires together CodeEditor, AnalysisForm, and ResultsDisplay
 * Requirements: 1.1, 1.4, 1.5, 9.5
 */
function App() {
  // State management for code editor
  const [code, setCode] = useState<string>('');
  const [language, setLanguage] = useState<SupportedLanguage>('python');
  
  // State for analysis results
  const [analysisResult, setAnalysisResult] = useState<AnalysisResult | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  /**
   * React Query mutation for code analysis
   * Requirements: 1.4, 8.1, 9.5
   */
  const analysisMutation = useMutation({
    mutationFn: async ({ code, language }: { code: string; language: SupportedLanguage }) => {
      return await analyzeCode({ code, language });
    },
    onSuccess: (data) => {
      // Clear any previous errors
      setErrorMessage(null);
      // Set the analysis result
      setAnalysisResult(data);
    },
    onError: (error: Error) => {
      // Clear any previous results
      setAnalysisResult(null);
      
      // Handle different error types
      if (error instanceof ApiError) {
        // Use the user-friendly error message from the API
        setErrorMessage(error.message);
      } else {
        // Generic error message for unexpected errors
        setErrorMessage('An unexpected error occurred. Please try again.');
      }
      
      console.error('Analysis error:', error);
    },
  });

  /**
   * Handle form submission
   * Requirements: 1.4
   */
  const handleSubmit = async (submittedCode: string, submittedLanguage: SupportedLanguage) => {
    // Trigger the mutation
    analysisMutation.mutate({ code: submittedCode, language: submittedLanguage });
  };

  /**
   * Handle code changes from editor
   * Requirements: 2.1
   */
  const handleCodeChange = (newCode: string) => {
    setCode(newCode);
  };

  /**
   * Handle language changes from editor
   * Requirements: 2.3
   */
  const handleLanguageChange = (newLanguage: SupportedLanguage) => {
    setLanguage(newLanguage);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50 to-gray-100">
      {/* Skip to main content link for accessibility */}
      <a 
        href="#main-content" 
        className="sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 focus:z-50 focus:px-4 focus:py-2 focus:bg-blue-600 focus:text-white focus:rounded-md focus:shadow-lg"
      >
        Skip to main content
      </a>

      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm sticky top-0 z-40 backdrop-blur-sm bg-white/95">
        <div className="container mx-auto px-4 py-6 max-w-6xl">
          <div className="flex items-center justify-between">
            <div className="animate-fade-in">
              <h1 className="text-3xl font-bold text-gray-900 bg-gradient-to-r from-blue-600 to-blue-800 bg-clip-text text-transparent">
                Complexity Explainer
              </h1>
              <p className="mt-1 text-sm text-gray-600">
                Analyze code complexity and receive intelligent insights
              </p>
            </div>
            <div className="hidden sm:flex items-center space-x-2 text-sm text-gray-500 animate-fade-in">
              <svg
                className="w-5 h-5 text-blue-600"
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
                  d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                />
              </svg>
              <span>Powered by AI</span>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main id="main-content" className="container mx-auto px-4 py-8 max-w-6xl">
        {/* Responsive Grid Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 lg:gap-8">
          {/* Left Column: Code Editor and Form */}
          <div className="space-y-6 animate-fade-in">
            <section 
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6"
              aria-labelledby="code-editor-heading"
            >
              <h2 id="code-editor-heading" className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                <svg 
                  className="w-6 h-6 mr-2 text-blue-600" 
                  xmlns="http://www.w3.org/2000/svg" 
                  fill="none" 
                  viewBox="0 0 24 24" 
                  stroke="currentColor"
                  aria-hidden="true"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
                </svg>
                Enter Your Code
              </h2>
              <CodeEditor
                value={code}
                language={language}
                onChange={handleCodeChange}
                onLanguageChange={handleLanguageChange}
              />
            </section>

            <section 
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6"
              aria-labelledby="analysis-form-heading"
            >
              <h2 id="analysis-form-heading" className="sr-only">
                Submit for Analysis
              </h2>
              <AnalysisForm
                code={code}
                language={language}
                onSubmit={handleSubmit}
                isLoading={analysisMutation.isPending}
              />
            </section>

            {/* Instructions Card (visible on mobile, hidden on large screens when results exist) */}
            {!analysisResult && !errorMessage && (
              <aside 
                className="lg:hidden bg-gradient-to-br from-blue-50 to-blue-100 border border-blue-200 rounded-lg p-6 shadow-sm animate-fade-in"
                aria-labelledby="instructions-heading-mobile"
              >
                <h3 id="instructions-heading-mobile" className="text-lg font-semibold text-blue-900 mb-3 flex items-center">
                  <svg 
                    className="w-5 h-5 mr-2" 
                    xmlns="http://www.w3.org/2000/svg" 
                    fill="none" 
                    viewBox="0 0 24 24" 
                    stroke="currentColor"
                    aria-hidden="true"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  How to Use
                </h3>
                <ol className="text-sm text-blue-800 space-y-2 list-decimal list-inside">
                  <li>Select your programming language from the dropdown</li>
                  <li>Paste or type your code in the editor</li>
                  <li>Click "Analyze Code" to receive insights</li>
                  <li>Review the complexity score, risk level, and suggestions</li>
                </ol>
              </aside>
            )}
          </div>

          {/* Right Column: Results Display */}
          <div className="space-y-6 animate-fade-in" style={{ animationDelay: '0.1s' }}>
            <section 
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 min-h-[400px]"
              aria-labelledby="results-heading"
            >
              <h2 id="results-heading" className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                <svg 
                  className="w-6 h-6 mr-2 text-blue-600" 
                  xmlns="http://www.w3.org/2000/svg" 
                  fill="none" 
                  viewBox="0 0 24 24" 
                  stroke="currentColor"
                  aria-hidden="true"
                >
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-3 7h3m-3 4h3m-6-4h.01M9 16h.01" />
                </svg>
                Analysis Results
              </h2>
              <ResultsDisplay
                result={analysisResult}
                error={errorMessage}
              />
            </section>

            {/* Instructions Card (visible on large screens when no results) */}
            {!analysisResult && !errorMessage && (
              <aside 
                className="hidden lg:block bg-gradient-to-br from-blue-50 to-blue-100 border border-blue-200 rounded-lg p-6 shadow-sm animate-fade-in"
                aria-labelledby="instructions-heading-desktop"
              >
                <h3 id="instructions-heading-desktop" className="text-lg font-semibold text-blue-900 mb-3 flex items-center">
                  <svg 
                    className="w-5 h-5 mr-2" 
                    xmlns="http://www.w3.org/2000/svg" 
                    fill="none" 
                    viewBox="0 0 24 24" 
                    stroke="currentColor"
                    aria-hidden="true"
                  >
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                  </svg>
                  How to Use
                </h3>
                <ol className="text-sm text-blue-800 space-y-2 list-decimal list-inside">
                  <li>Select your programming language from the dropdown</li>
                  <li>Paste or type your code in the editor</li>
                  <li>Click "Analyze Code" to receive insights</li>
                  <li>Review the complexity score, risk level, and suggestions</li>
                </ol>
              </aside>
            )}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-16 border-t border-gray-200 bg-white shadow-inner" role="contentinfo">
        <div className="container mx-auto px-4 py-6 max-w-6xl">
          <div className="flex flex-col sm:flex-row items-center justify-between text-sm text-gray-600">
            <p className="flex items-center">
              <svg 
                className="w-4 h-4 mr-1 text-gray-500" 
                xmlns="http://www.w3.org/2000/svg" 
                fill="none" 
                viewBox="0 0 24 24" 
                stroke="currentColor"
                aria-hidden="true"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" />
              </svg>
              © 2024 Complexity Explainer. Built with React and FastAPI.
            </p>
            <p className="mt-2 sm:mt-0 flex items-center">
              <svg 
                className="w-4 h-4 mr-1 text-gray-500" 
                xmlns="http://www.w3.org/2000/svg" 
                fill="none" 
                viewBox="0 0 24 24" 
                stroke="currentColor"
                aria-hidden="true"
              >
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 21a4 4 0 01-4-4V5a2 2 0 012-2h4a2 2 0 012 2v12a4 4 0 01-4 4zm0 0h12a2 2 0 002-2v-4a2 2 0 00-2-2h-2.343M11 7.343l1.657-1.657a2 2 0 012.828 0l2.829 2.829a2 2 0 010 2.828l-8.486 8.485M7 17h.01" />
              </svg>
              Supports: Java, Python, JavaScript, C#, SQL, YAML
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
