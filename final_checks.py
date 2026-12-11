#!/usr/bin/env python
"""Final verification for Module 5."""
import subprocess
import sys
import os

# Change to script directory
os.chdir(os.path.dirname(os.path.abspath(__file__)))

print("Running final checks for Module 5...")
print("=" * 70)

# Check 1: All pytest tests
print("\n[1/3] Running all pytest tests...")
try:
    result = subprocess.run(
        ["uv", "run", "pytest"], 
        capture_output=True, 
        text=True,
        timeout=120
    )
    with open("FINAL_all_pytest.txt", "w", encoding="utf-8") as f:
        f.write(result.stdout)
        f.write(result.stderr)
    
    # Print summary
    lines = result.stdout.split('\n')
    for line in lines:
        if 'passed' in line.lower() or 'failed' in line.lower() or 'error' in line.lower():
            print(f"  {line}")
    
    if result.returncode == 0:
        print("  ✓ All tests PASSED")
    else:
        print(f"  ✗ Tests FAILED (exit code {result.returncode})")
except Exception as e:
    print(f"  ✗ Error running pytest: {e}")

# Check 2: check.py
print("\n[2/3] Running check.py...")
try:
    result = subprocess.run(
        ["uv", "run", "python", "check.py"],
        capture_output=True,
        text=True,
        timeout=60
    )
    with open("FINAL_check_py.txt", "w", encoding="utf-8") as f:
        f.write(result.stdout)
        f.write(result.stderr)
    
    lines = result.stdout.split('\n')
    pass_count = sum(1 for line in lines if 'PASS' in line)
    fail_count = sum(1 for line in lines if 'FAIL' in line)
    print(f"  PASS: {pass_count}, FAIL: {fail_count}")
    
    if result.returncode == 0:
        print("  ✓ check.py PASSED")
    else:
        print(f"  ✗ check.py FAILED (exit code {result.returncode})")
except Exception as e:
    print(f"  ✗ Error running check.py: {e}")

# Check 3: Approval links and decide
print("\n[3/3] Testing approval links and decide...")
try:
    sys.path.insert(0, '.')
    import approvals
    
    claims = approvals.waiting_claims()
    
    with open("FINAL_links_and_decide.txt", "w", encoding="utf-8") as f:
        if not claims:
            f.write("No claims waiting\n")
            print("  ✗ No claims waiting for manager")
        else:
            claim = claims[0]
            approve_link = claim['links']['approve_link']
            
            f.write(f"Claim: {claim['claim_id']}\n")
            f.write(f"Approve link: {approve_link}\n\n")
            
            print(f"  Found claim: {claim['claim_id']}")
            print(f"  Approve link: {approve_link[:50]}...")
            
            # Test decide
            token = approvals.token_from_link(approve_link)
            
            # First decision
            result1 = approvals.decide(token)
            msg1 = approvals.result_message(result1)
            f.write(f"First decide: {msg1}\n")
            print(f"  First decide: {msg1}")
            
            # Second decision
            result2 = approvals.decide(token)
            msg2 = approvals.result_message(result2)
            f.write(f"Second decide: {msg2}\n")
            print(f"  Second decide: {msg2}")
            
            if 'recorded' in msg1.lower() and 'already' in msg2.lower():
                print("  ✓ Decide logic works correctly")
            else:
                print("  ✗ Unexpected decide behavior")
                
except Exception as e:
    print(f"  ✗ Error testing approvals: {e}")
    import traceback
    with open("FINAL_links_and_decide.txt", "w") as f:
        f.write(f"Error: {e}\n")
        f.write(traceback.format_exc())

print("\n" + "=" * 70)
print("Final checks complete. Results saved to FINAL_*.txt files.")
print("=" * 70)
