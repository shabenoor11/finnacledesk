"""Run all required checks for Module 5."""
import subprocess
import sys

print("=" * 70)
print("MODULE 5 VERIFICATION")
print("=" * 70)

# Test 1: Module 5 tests
print("\n1. Running tests/test_module5.py...")
result1 = subprocess.run([sys.executable, "-m", "pytest", "tests/test_module5.py", "-v"], 
                        capture_output=True, text=True)
print(result1.stdout)
if result1.stderr:
    print(result1.stderr)
test5_pass = result1.returncode == 0
print(f"Status: {'PASS' if test5_pass else 'FAIL'}")

# Test 2: All tests
print("\n2. Running all tests (uv run pytest)...")
result2 = subprocess.run(["uv", "run", "pytest"], capture_output=True, text=True)
# Just get the summary line
lines = result2.stdout.strip().split('\n')
for line in lines[-5:]:
    print(line)
all_tests_pass = result2.returncode == 0
print(f"Status: {'PASS' if all_tests_pass else 'FAIL'}")

# Test 3: Approval links (handle encoding carefully)
print("\n3. Getting approval links...")
sys.stdout.reconfigure(encoding='utf-8')
try:
    import approvals
    claims = approvals.waiting_claims()
    if claims:
        claim = claims[0]
        print(f"Found waiting claim: {claim['claim_id']}")
        approve_link = claim['links']['approve_link']
        reject_link = claim['links']['reject_link']
        print(f"Approve: {approve_link}")
        print(f"Reject:  {reject_link}")
        
        # Save links for later use
        with open("test_links.txt", "w") as f:
            f.write(f"{approve_link}\n{reject_link}\n")
        print("Status: PASS")
        links_found = True
    else:
        print("No claims waiting")
        links_found = False
except Exception as e:
    print(f"Error: {e}")
    links_found = False

# Test 4: check.py
print("\n4. Running check.py...")
result4 = subprocess.run(["uv", "run", "python", "check.py"], capture_output=True, text=True)
check_lines = result4.stdout.strip().split('\n')
for line in check_lines[-10:]:
    print(line)
check_pass = result4.returncode == 0
print(f"Status: {'PASS' if check_pass else 'FAIL'}")

print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"1. Module 5 tests: {'PASS' if test5_pass else 'FAIL'}")
print(f"2. All tests: {'PASS' if all_tests_pass else 'FAIL'}")
print(f"3. Approval links: {'PASS' if links_found else 'FAIL'}")
print(f"4. check.py: {'PASS' if check_pass else 'FAIL'}")
print("=" * 70)
