"""
Simple script to verify configuration setup.
Run this to check if configuration validation is working.
"""

import os
import sys

print("Configuration Verification")
print("=" * 60)

# Test 1: Check if required environment variables are set
print("\n1. Checking environment variables...")
required_vars = ["DATABASE_URL", "OPENAI_API_KEY"]
missing_vars = [var for var in required_vars if var not in os.environ]
for key, value in os.environ.items():
    print(f"{key} = {value}")
if missing_vars:
    print(f"   Missing required variables: {', '.join(missing_vars)}")
    print("   This is expected if you haven't set up .env yet")
    print("   Copy .env.example to .env and fill in the values")
else:
    print("   ✓ All required environment variables are set")

# Test 2: Try to import and validate configuration
print("\n2. Testing configuration module...")
try:
    from app.config import Settings
    print("   ✓ Configuration module imported successfully")
    
    if not missing_vars:
        print("\n3. Testing configuration validation...")
        try:
            settings = Settings()
            print("   ✓ Configuration validated successfully")
            print(f"   - Database URL: {settings.database_url[:30]}...")
            print(f"   - LLM Timeout: {settings.llm_timeout}s")
            print(f"   - Log Level: {settings.log_level}")
            print(f"   - Max Code Length: {settings.max_code_length}")
        except Exception as e:
            print(f"   ✗ Configuration validation failed: {e}")
    else:
        print("\n3. Skipping validation test (missing environment variables)")
        
except ImportError as e:
    print(f"   ✗ Failed to import configuration: {e}")
    print("   Make sure dependencies are installed: pip install -r requirements.txt")

print("\n" + "=" * 60)
print("Verification complete!")
print("=" * 60)
