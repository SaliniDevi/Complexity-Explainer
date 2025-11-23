/**
 * Environment validation script
 * Validates that all required environment variables are present
 * Requirements: 10.1, 10.4
 */

// Check for required environment variables
const requiredVars = ['VITE_API_URL'];
const missingVars = [];

console.log('Validating environment configuration...\n');

for (const varName of requiredVars) {
  const value = process.env[varName];
  if (!value || value.trim() === '') {
    missingVars.push(varName);
    console.error(`❌ Missing: ${varName}`);
  } else {
    console.log(`✓ Found: ${varName} = ${value}`);
  }
}

// Validate API URL format if present
if (process.env.VITE_API_URL) {
  try {
    const url = new URL(process.env.VITE_API_URL);
    if (!['http:', 'https:'].includes(url.protocol)) {
      console.error(`❌ Invalid protocol in VITE_API_URL: ${url.protocol}`);
      process.exit(1);
    }
    console.log(`✓ Valid API URL format`);
  } catch (error) {
    console.error(`❌ Invalid VITE_API_URL format: ${error.message}`);
    process.exit(1);
  }
}

if (missingVars.length > 0) {
  console.error(`\n❌ Validation failed: Missing required environment variables: ${missingVars.join(', ')}`);
  console.error('Please copy .env.example to .env and configure the variables.');
  process.exit(1);
}

console.log('\n✓ Environment configuration is valid!');
process.exit(0);
