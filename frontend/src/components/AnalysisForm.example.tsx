/**
 * Example usage of AnalysisForm component
 * 
 * This file demonstrates how to integrate the AnalysisForm component
 * into your application.
 */

import React, { useState } from 'react';
import { AnalysisForm } from './AnalysisForm';
import { SupportedLanguage, AnalysisResult } from '../types';
import { analyzeCode } from '../services/api';

export function AnalysisFormExample() {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState<SupportedLanguage>('python');
  const [isLoading, setIsLoading] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (code: string, language: SupportedLanguage) => {
    setIsLoading(true);
    setError(null);
    setResult(null);

    try {
      const analysisResult = await analyzeCode({ code, language });
      setResult(analysisResult);
    } catch (err: any) {
      setError(err.message || 'An error occurred during analysis');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div>
      <AnalysisForm
        code={code}
        language={language}
        onSubmit={handleSubmit}
        isLoading={isLoading}
      />

      {/* Display results or errors */}
      {error && <div className="error">{error}</div>}
      {result && <div className="result">{JSON.stringify(result)}</div>}
    </div>
  );
}
