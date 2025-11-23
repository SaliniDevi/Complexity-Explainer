"""
Manual test script for security features.

Tests:
1. CORS configuration
2. Rate limiting (100 requests per minute per IP)
3. Request size limits (50KB max)
"""

import asyncio
import httpx
import time
from datetime import datetime


BASE_URL = "http://localhost:8000"


async def test_cors_headers():
    """Test CORS headers are properly configured."""
    print("\n=== Testing CORS Configuration ===")
    
    async with httpx.AsyncClient() as client:
        # Test preflight request
        response = await client.options(
            f"{BASE_URL}/api/analyze",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type"
            }
        )
        
        print(f"Preflight Status: {response.status_code}")
        print(f"Access-Control-Allow-Origin: {response.headers.get('access-control-allow-origin')}")
        print(f"Access-Control-Allow-Methods: {response.headers.get('access-control-allow-methods')}")
        print(f"Access-Control-Allow-Headers: {response.headers.get('access-control-allow-headers')}")
        
        if response.status_code == 200:
            print("✓ CORS preflight successful")
        else:
            print("✗ CORS preflight failed")


async def test_request_size_limit():
    """Test request size limit (50KB max)."""
    print("\n=== Testing Request Size Limit ===")
    
    async with httpx.AsyncClient() as client:
        # Test with small request (should succeed)
        small_code = "def hello():\n    print('Hello')"
        try:
            response = await client.post(
                f"{BASE_URL}/api/analyze",
                json={
                    "code": small_code,
                    "language": "python"
                },
                timeout=35.0
            )
            print(f"Small request status: {response.status_code}")
            if response.status_code in [200, 503]:  # 503 if LLM not configured
                print("✓ Small request accepted")
            else:
                print(f"✗ Small request failed: {response.text}")
        except Exception as e:
            print(f"✗ Small request error: {e}")
        
        # Test with large request (should fail with 413)
        # Create a code snippet larger than 50KB
        large_code = "# " + ("x" * 51000)  # 51KB
        try:
            response = await client.post(
                f"{BASE_URL}/api/analyze",
                json={
                    "code": large_code,
                    "language": "python"
                },
                timeout=35.0
            )
            print(f"Large request status: {response.status_code}")
            if response.status_code == 413:
                print("✓ Large request rejected with 413")
                print(f"Response: {response.json()}")
            else:
                print(f"✗ Large request should have been rejected but got: {response.status_code}")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 413:
                print("✓ Large request rejected with 413")
            else:
                print(f"✗ Unexpected status: {e.response.status_code}")
        except Exception as e:
            print(f"Error: {e}")


async def test_rate_limiting():
    """Test rate limiting (100 requests per minute per IP)."""
    print("\n=== Testing Rate Limiting ===")
    print("Sending 105 requests rapidly to test rate limit...")
    
    async with httpx.AsyncClient() as client:
        success_count = 0
        rate_limited_count = 0
        error_count = 0
        
        # Send requests rapidly
        for i in range(105):
            try:
                response = await client.post(
                    f"{BASE_URL}/api/analyze",
                    json={
                        "code": f"def test{i}():\n    pass",
                        "language": "python"
                    },
                    timeout=2.0  # Short timeout for this test
                )
                
                if response.status_code == 429:
                    rate_limited_count += 1
                    if rate_limited_count == 1:
                        print(f"✓ Rate limit triggered at request {i + 1}")
                        print(f"Response: {response.json()}")
                elif response.status_code in [200, 503]:
                    success_count += 1
                else:
                    error_count += 1
                    
            except httpx.TimeoutException:
                # Timeout is expected for some requests due to LLM calls
                success_count += 1
            except Exception as e:
                error_count += 1
                if error_count == 1:
                    print(f"Error on request {i + 1}: {e}")
            
            # Small delay to avoid overwhelming the server
            if i % 10 == 0:
                print(f"Progress: {i + 1}/105 requests sent")
                await asyncio.sleep(0.1)
        
        print(f"\nResults:")
        print(f"  Successful: {success_count}")
        print(f"  Rate limited (429): {rate_limited_count}")
        print(f"  Errors: {error_count}")
        
        if rate_limited_count > 0:
            print("✓ Rate limiting is working")
        else:
            print("✗ Rate limiting did not trigger (expected at least some 429 responses)")


async def test_health_endpoint():
    """Test health endpoint is accessible."""
    print("\n=== Testing Health Endpoint ===")
    
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(f"{BASE_URL}/health")
            print(f"Health check status: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"Response: {data}")
                print("✓ Health endpoint accessible")
            else:
                print(f"✗ Health endpoint returned: {response.status_code}")
        except Exception as e:
            print(f"✗ Health endpoint error: {e}")


async def main():
    """Run all security tests."""
    print("=" * 60)
    print("Security Features Test Suite")
    print("=" * 60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Target: {BASE_URL}")
    print("\nNote: Make sure the backend server is running!")
    print("=" * 60)
    
    # Run tests
    await test_health_endpoint()
    await test_cors_headers()
    await test_request_size_limit()
    await test_rate_limiting()
    
    print("\n" + "=" * 60)
    print("Test suite completed")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
