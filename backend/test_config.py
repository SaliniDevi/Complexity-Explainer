"""
Quick test to verify configuration validation works.
This script tests that the configuration fails fast on missing variables.
"""

import os
import sys
from pathlib import Path

# Add app directory to path
sys.path.insert(0, str(Path(__file__).parent))

def test_missing_required_vars():
    """Test that missing required variables cause immediate failure."""
    print("Testing configuration validation...")
    
    # Clear any existing environment variables
    env_vars_to_clear = [
        "DATABASE_URL",
        "OPENAI_API_KEY",
    ]
    
    for var in env_vars_to_clear:
        if var in os.environ:
            del os.environ[var]
    
    print("\n1. Testing with missing required variables...")
    try:
        from app.config import get_settings, reset_settings
        reset_settings()
        settings = get_settings()
        print("❌ FAILED: Should have raised an error for missing variables")
        return False
    except SystemExit:
        print("✓ PASSED: Configuration correctly failed on missing variables")
    
    # Now set the required variables
    print("\n2. Testing with all required variables set...")
    os.environ["DATABASE_URL"] = "postgresql+asyncpg://user:pass@localhost:5432/testdb"
    os.environ["OPENAI_API_KEY"] = "sk-test-key-123"
    
    try:
        from app.config import reset_settings, get_settings
        reset_settings()
        settings = get_settings()
        print(f"✓ PASSED: Configuration loaded successfully")
        print(f"  - Database URL: {settings.database_url[:30]}...")
        print(f"  - LLM Timeout: {settings.llm_timeout}s")
        print(f"  - Log Level: {settings.log_level}")
        print(f"  - CORS Origins: {settings.get_cors_origins_list()}")
        return True
    except Exception as e:
        print(f"❌ FAILED: {e}")
        return False

def test_invalid_values():
    """Test that invalid values are rejected."""
    print("\n3. Testing with invalid database URL...")
    os.environ["DATABASE_URL"] = "mysql://invalid"
    os.environ["OPENAI_API_KEY"] = "sk-test-key"
    
    try:
        from app.config import reset_settings, get_settings
        reset_settings()
        settings = get_settings()
        print("❌ FAILED: Should have rejected invalid database URL")
        return False
    except SystemExit:
        print("✓ PASSED: Invalid database URL correctly rejected")
        return True

if __name__ == "__main__":
    print("=" * 60)
    print("Configuration Validation Tests")
    print("=" * 60)
    
    results = []
    results.append(test_missing_required_vars())
    results.append(test_invalid_values())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✓ All configuration tests passed!")
        print("=" * 60)
        sys.exit(0)
    else:
        print("❌ Some configuration tests failed")
        print("=" * 60)
        sys.exit(1)
