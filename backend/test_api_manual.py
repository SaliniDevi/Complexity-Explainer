"""
Manual test script for API endpoints.
Tests the /api/analyze and /health endpoints.
"""

import asyncio
import sys
import os
from datetime import datetime

# Load test environment variables
from dotenv import load_dotenv
load_dotenv('.env.test')

# Add the backend directory to the path
sys.path.insert(0, '.')

from app.main import app
from app.schemas import AnalyzeRequest
from fastapi.testclient import TestClient


def test_health_endpoint():
    """Test the health check endpoint."""
    print("\n=== Testing Health Endpoint ===")
    
    client = TestClient(app)
    response = client.get("/health")
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert "status" in data
    assert "database" in data
    assert "timestamp" in data
    
    print("✓ Health endpoint test passed")


def test_analyze_endpoint_validation():
    """Test input validation on analyze endpoint."""
    print("\n=== Testing Analyze Endpoint Validation ===")
    
    client = TestClient(app)
    
    # Test 1: Empty code should fail
    print("\nTest 1: Empty code")
    response = client.post(
        "/api/analyze",
        json={"code": "", "language": "python"}
    )
    print(f"Status Code: {response.status_code}")
    assert response.status_code == 422, "Empty code should return 422"
    print("✓ Empty code validation passed")
    
    # Test 2: Invalid language should fail
    print("\nTest 2: Invalid language")
    response = client.post(
        "/api/analyze",
        json={"code": "print('hello')", "language": "invalid"}
    )
    print(f"Status Code: {response.status_code}")
    assert response.status_code == 422, "Invalid language should return 422"
    print("✓ Invalid language validation passed")
    
    # Test 3: Valid input structure (will fail on LLM call without API key)
    print("\nTest 3: Valid input structure")
    response = client.post(
        "/api/analyze",
        json={"code": "print('hello')", "language": "python"}
    )
    print(f"Status Code: {response.status_code}")
    # This will likely fail with 503 due to missing OpenAI key, which is expected
    if response.status_code == 503:
        print("✓ Valid input accepted (LLM service unavailable as expected)")
    elif response.status_code == 200:
        print("✓ Valid input accepted and processed successfully")
        data = response.json()
        print(f"Response keys: {data.keys()}")
        assert "explanation" in data
        assert "score" in data
        assert "risk" in data
        assert "suggestions" in data
        assert "analysisId" in data
    else:
        print(f"Unexpected status code: {response.status_code}")
        print(f"Response: {response.json()}")


def test_root_endpoint():
    """Test the root endpoint."""
    print("\n=== Testing Root Endpoint ===")
    
    client = TestClient(app)
    response = client.get("/")
    
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.json()}")
    
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    
    print("✓ Root endpoint test passed")


def test_schema_validation():
    """Test Pydantic schema validation."""
    print("\n=== Testing Schema Validation ===")
    
    # Test AnalyzeRequest validation
    print("\nTest: AnalyzeRequest with valid data")
    request = AnalyzeRequest(
        code="def hello():\n    print('world')",
        language="python"
    )
    assert request.code == "def hello():\n    print('world')"
    assert request.language == "python"
    print("✓ AnalyzeRequest validation passed")
    
    # Test invalid language
    print("\nTest: AnalyzeRequest with invalid language")
    try:
        request = AnalyzeRequest(
            code="print('hello')",
            language="invalid"
        )
        print("✗ Should have raised validation error")
    except Exception as e:
        print(f"✓ Validation error raised as expected: {type(e).__name__}")


if __name__ == "__main__":
    print("=" * 60)
    print("API Endpoint Manual Tests")
    print("=" * 60)
    
    try:
        test_root_endpoint()
        test_health_endpoint()
        test_schema_validation()
        test_analyze_endpoint_validation()
        
        print("\n" + "=" * 60)
        print("All tests completed!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
