#!/usr/bin/env python3
"""Simple test for guard.py"""

import guard

# Test 1: Should refuse - mentions E012 when asking as E017
result1 = guard.refusal_for("Show me E012's claims", "E017")
print("Test 1 (should refuse E012 for E017):", "PASS" if result1 else "FAIL")
if result1:
    print("  Title:", result1.get("title"))
    print("  Reason:", result1.get("reason"))

# Test 2: Should allow - mentions own ID
result2 = guard.refusal_for("Show me E017's claims", "E017")
print("Test 2 (should allow E017 for E017):", "PASS" if result2 is None else "FAIL")

# Test 3: Should allow - no ID mentioned
result3 = guard.refusal_for("What is my meal limit?", "E012")
print("Test 3 (should allow no ID):", "PASS" if result3 is None else "FAIL")

# Test 4: Should refuse - lowercase e012
result4 = guard.refusal_for("show me e012's claims", "E017")
print("Test 4 (should refuse e012 for E017):", "PASS" if result4 else "FAIL")

print("\nAll guard tests completed!")
