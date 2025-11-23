/**
 * Environment Configuration Module
 * Validates and exports environment variables
 * Requirements: 10.1, 10.4
 */

interface EnvironmentConfig {
  apiUrl: string;
  isDevelopment: boolean;
  isProduction: boolean;
}

/**
 * Validates that all required environment variables are present
 * Throws an error if any required variable is missing
 * Requirements: 10.4
 */
function validateEnvironment(): void {
  const requiredVars = ['VITE_API_URL'];
  const missingVars: string[] = [];

  for (const varName of requiredVars) {
    const value = import.meta.env[varName];
    if (!value || value.trim() === '') {
      missingVars.push(varName);
    }
  }

  if (missingVars.length > 0) {
    const errorMessage = `Missing required environment variables: ${missingVars.join(', ')}. Please check your .env file.`;
    console.error('[Environment Error]', errorMessage);
    throw new Error(errorMessage);
  }
}

/**
 * Validates API URL format
 * Requirements: 10.1
 */
function validateApiUrl(url: string): void {
  try {
    const parsed = new URL(url);
    if (!['http:', 'https:'].includes(parsed.protocol)) {
      throw new Error('API URL must use http or https protocol');
    }
  } catch (error) {
    throw new Error(`Invalid VITE_API_URL format: ${url}. Must be a valid URL.`);
  }
}

/**
 * Initialize and validate environment configuration
 * Requirements: 10.1, 10.4
 */
function initializeConfig(): EnvironmentConfig {
  // Validate all required variables are present
  validateEnvironment();

  const apiUrl = import.meta.env.VITE_API_URL as string;

  // Validate API URL format
  validateApiUrl(apiUrl);

  // Log configuration in development mode
  if (import.meta.env.DEV) {
    console.log('[Environment] Configuration loaded:', {
      apiUrl,
      mode: import.meta.env.MODE,
    });
  }

  return {
    apiUrl: apiUrl.replace(/\/$/, ''), // Remove trailing slash if present
    isDevelopment: import.meta.env.DEV,
    isProduction: import.meta.env.PROD,
  };
}

// Initialize and export configuration
// This will throw an error at startup if configuration is invalid
export const config = initializeConfig();

// Export for testing purposes
export { validateEnvironment, validateApiUrl };
