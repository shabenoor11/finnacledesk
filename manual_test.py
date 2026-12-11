"""Manual test of the links module."""
import sqlite3
from links import sign, make_token, check_token, record_decision

# Test 1: sign function
print("Test 1: sign()")
result = sign("EXP-0035.approve.1800172800", b"k" * 32)
expected = "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"
print(f"  Result: {result}")
print(f"  Expected: {expected}")
print(f"  PASS: {result == expected}")

# Test 2: make_token
print("\nTest 2: make_token()")
token = make_token("EXP-0035", "approve", 1800172800, b"k" * 32)
print(f"  Token: {token}")
print(f"  PASS: {token.startswith('EXP-0035.approve.') and token.count('.') == 3}")

# Test 3: check_token with valid token
print("\nTest 3: check_token() with valid token")
result = check_token(token, b"k" * 32, 1800000000)
print(f"  Result: {result}")
print(f"  PASS: {result == ('ok', 'EXP-0035', 'approve')}")

# Test 4: check_token with altered token
print("\nTest 4: check_token() with altered token")
altered = token[:-1] + ("0" if token[-1] != "0" else "1")
result = check_token(altered, b"k" * 32, 1800000000)
print(f"  Result: {result}")
print(f"  PASS: {result == ('invalid', '', '')}")

# Test 5: check_token with expired token
print("\nTest 5: check_token() with expired token")
expired_token = make_token("EXP-0035", "reject", 1800000000, b"k" * 32)
result = check_token(expired_token, b"k" * 32, 1800000000)
print(f"  Result: {result}")
print(f"  PASS: {result == ('expired', 'EXP-0035', 'reject')}")

# Test 6: record_decision
print("\nTest 6: record_decision()")
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, status TEXT, decided_by TEXT)")
conn.execute("INSERT INTO claims VALUES ('EXP-0035', 'manager_review', '')")
first = record_decision(conn, "EXP-0035", "approved")
print(f"  First click result: {first}")
print(f"  PASS first click: {first == True}")
row = conn.execute("SELECT status, decided_by FROM claims WHERE claim_id = 'EXP-0035'").fetchone()
print(f"  Database state: status={row[0]}, decided_by={row[1]}")
print(f"  PASS database: {row == ('approved', 'manager')}")
second = record_decision(conn, "EXP-0035", "rejected")
print(f"  Second click result: {second}")
print(f"  PASS second click: {second == False}")
row2 = conn.execute("SELECT status FROM claims WHERE claim_id = 'EXP-0035'").fetchone()
print(f"  Database state after second: status={row2[0]}")
print(f"  PASS unchanged: {row2[0] == 'approved'}")

print("\nAll manual tests completed!")
