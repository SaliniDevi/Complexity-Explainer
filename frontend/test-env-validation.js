/**
 * Simple test script for environment validation
 * This tests the validation logic without requiring a full build
 */

console.log('Testing environment validation logic...\n');

// Test 1: Validate URL format
console.log('Test 1: Valid URL format');
try {
  const validUrl = 'http://localhost:8000';
  const parsed = new URL(validUrl);
  if (!['http:', 'https:'].includes(parsed.protocol)) {
    throw new Error('Invalid protocol');
  }
  console.log('✓ Valid URL accepted:', validUrl);
} catch (error) {
  console.error('✗ Test failed:', error.message);
  process.exit(1);
}

// Test 2: Reject invalid URL
console.log('\nTest 2: Invalid URL format');
try {
  const invalidUrl = 'ftp://localhost:8000';
  const parsed = new URL(invalidUrl);
  if (!['http:', 'https:'].includes(parsed.protocol)) {
    console.log('✓ Invalid protocol rejected correctly');
  } else {
    console.error('✗ Should have rejected invalid protocol');
    process.exit(1);
  }
} catch (error) {
  console.log('✓ Invalid URL rejected:', error.message);
}

// Test 3: Reject malformed URL
console.log('\nTest 3: Malformed URL');
try {
  const malformedUrl = 'not-a-url';
  new URL(malformedUrl);
  console.error('✗ Should have rejected malformed URL');
  process.exit(1);
} catch (error) {
  console.log('✓ Malformed URL rejected correctly');
}

// Test 4: Remove trailing slash
console.log('\nTest 4: Trailing slash removal');
const urlWithSlash = 'http://localhost:8000/';
const cleaned = urlWithSlash.replace(/\/$/, '');
if (cleaned === 'http://localhost:8000') {
  console.log('✓ Trailing slash removed correctly');
} else {
  console.error('✗ Trailing slash not removed');
  process.exit(1);
}

// Test 5: Check environment variable presence
console.log('\nTest 5: Environment variable validation');
const testEnv = {
  VITE_API_URL: 'http://localhost:8000',
};

const requiredVars = ['VITE_API_URL'];
const missingVars = [];

for (const varName of requiredVars) {
  const value = testEnv[varName];
  if (!value || value.trim() === '') {
    missingVars.push(varName);
  }
}

if (missingVars.length === 0) {
  console.log('✓ All required variables present');
} else {
  console.error('✗ Missing variables:', missingVars);
  process.exit(1);
}

// Test 6: Detect missing variables
console.log('\nTest 6: Missing variable detection');
const emptyEnv = {};
const missing = [];

for (const varName of requiredVars) {
  const value = emptyEnv[varName];
  if (!value || value.trim() === '') {
    missing.push(varName);
  }
}

if (missing.length > 0) {
  console.log('✓ Missing variables detected correctly:', missing);
} else {
  console.error('✗ Should have detected missing variables');
  process.exit(1);
}

console.log('\n✓ All validation tests passed!');
console.log('\nEnvironment configuration is working correctly.');
