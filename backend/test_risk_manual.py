"""
Manual test script for risk classification function.
Run this with: python test_risk_manual.py
"""

import sys
sys.path.insert(0, '.')

from app.complexity_analyzer import classify_risk


def test_risk_classification():
    """Test the risk classification function."""
    print("Testing risk classification function...")
    print("-" * 50)
    
    # Test boundary values
    test_cases = [
        (0, "Low"),
        (33, "Low"),
        (34, "Medium"),
        (50, "Medium"),
        (66, "Medium"),
        (67, "High"),
        (100, "High"),
    ]
    
    all_passed = True
    
    for score, expected in test_cases:
        result = classify_risk(score)
        status = "✓" if result == expected else "✗"
        print(f"{status} Score {score:3d}: {result:6s} (expected: {expected})")
        if result != expected:
            all_passed = False
    
    print("-" * 50)
    
    # Test determinism
    print("\nTesting determinism...")
    for score in [0, 33, 34, 66, 67, 100]:
        result1 = classify_risk(score)
        result2 = classify_risk(score)
        status = "✓" if result1 == result2 else "✗"
        print(f"{status} Score {score}: {result1} == {result2}")
        if result1 != result2:
            all_passed = False
    
    print("-" * 50)
    
    # Test invalid inputs
    print("\nTesting invalid inputs...")
    try:
        classify_risk(-1)
        print("✗ Should have raised ValueError for score -1")
        all_passed = False
    except ValueError as e:
        print(f"✓ Correctly raised ValueError for score -1: {e}")
    
    try:
        classify_risk(101)
        print("✗ Should have raised ValueError for score 101")
        all_passed = False
    except ValueError as e:
        print(f"✓ Correctly raised ValueError for score 101: {e}")
    
    print("-" * 50)
    
    if all_passed:
        print("\n✓ All tests passed!")
        return 0
    else:
        print("\n✗ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(test_risk_classification())
