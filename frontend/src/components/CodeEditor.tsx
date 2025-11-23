import React from 'react';
import { Editor } from '@monaco-editor/react';
import { SupportedLanguage } from '../types';

interface CodeEditorProps {
  value: string;
  language: SupportedLanguage;
  onChange: (value: string) => void;
  onLanguageChange: (lang: SupportedLanguage) => void;
}

/**
 * CodeEditor component with Monaco Editor integration
 * Requirements: 2.1, 2.2, 2.3, 2.4
 */
export function CodeEditor({ value, language, onChange, onLanguageChange }: CodeEditorProps) {
  const characterCount = value.length;
  const showWarning = characterCount > 10000;

  // Map our language types to Monaco editor language identifiers
  const getMonacoLanguage = (lang: SupportedLanguage): string => {
    const languageMap: Record<SupportedLanguage, string> = {
      java: 'java',
      python: 'python',
      javascript: 'javascript',
      csharp: 'csharp',
      sql: 'sql',
      yaml: 'yaml',
    };
    return languageMap[lang];
  };

  const handleEditorChange = (newValue: string | undefined) => {
    onChange(newValue || '');
  };

  const handleLanguageSelect = (event: React.ChangeEvent<HTMLSelectElement>) => {
    onLanguageChange(event.target.value as SupportedLanguage);
  };

  return (
    <div className="flex flex-col gap-3" role="group" aria-label="Code editor">
      {/* Language Selector */}
      <div className="flex items-center justify-between">
        <label htmlFor="language-select" className="text-sm font-medium text-gray-700">
          Language
        </label>
        <select
          id="language-select"
          value={language}
          onChange={handleLanguageSelect}
          className="px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all duration-200 hover:border-gray-400 cursor-pointer bg-white"
          aria-label="Select programming language"
        >
          <option value="java">Java</option>
          <option value="python">Python</option>
          <option value="javascript">JavaScript</option>
          <option value="csharp">C#</option>
          <option value="sql">SQL</option>
          <option value="yaml">YAML</option>
        </select>
      </div>

      {/* Monaco Editor */}
      <div 
        className="border border-gray-300 rounded-md overflow-hidden shadow-sm hover:shadow-md transition-shadow duration-200 focus-within:ring-2 focus-within:ring-blue-500 focus-within:border-blue-500"
        role="region"
        aria-label="Code input area"
      >
        <Editor
          height="400px"
          language={getMonacoLanguage(language)}
          value={value}
          onChange={handleEditorChange}
          theme="vs-light"
          options={{
            minimap: { enabled: false },
            fontSize: 14,
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            automaticLayout: true,
            tabSize: 2,
            wordWrap: 'on',
            accessibilitySupport: 'on',
            ariaLabel: 'Code editor',
          }}
        />
      </div>

      {/* Character Count and Warning */}
      <div className="flex items-center justify-between text-sm">
        <span className="text-gray-600 tabular-nums" aria-live="polite">
          Characters: {characterCount.toLocaleString()}
        </span>
        {showWarning && (
          <span 
            className="text-amber-600 font-medium flex items-center gap-1 animate-fade-in"
            role="alert"
            aria-live="polite"
          >
            <svg 
              className="w-4 h-4" 
              xmlns="http://www.w3.org/2000/svg" 
              fill="none" 
              viewBox="0 0 24 24" 
              stroke="currentColor"
              aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
            </svg>
            Large code snippet may take longer to process
          </span>
        )}
      </div>
    </div>
  );
}
