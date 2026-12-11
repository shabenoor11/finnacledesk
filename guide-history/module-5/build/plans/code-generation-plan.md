# Module 5: Code Generation Plan

## Preparation
- [x] Import required modules at the top of `links.py`: `import hmac` and `import hashlib`
- [x] Import `import re` for pattern matching in `check_token()`

## Step 1: Implement sign()
- [x] Remove the `raise NotImplementedError` line from `sign()`
- [x] Encode the payload string as UTF-8: `payload.encode('utf-8')`
- [x] Create HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hex: `.hexdigest()`
- [x] Verify the function returns exactly 64 lowercase hex characters

## Step 2: Implement make_token()
- [x] Remove the `raise NotImplementedError` line from `make_token()`
- [x] Build the payload: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign(payload, key)` to get the signature
- [x] Return the token: `f"{payload}.{signature}"`

## Step 3: Implement check_token() - structure and form validation
- [x] Remove the `raise NotImplementedError` line from `check_token()`
- [x] Split the token by dots: `parts = token.split('.')`
- [x] Check if there are exactly 4 parts; if not, return `("invalid", "", "")`
- [x] Extract the four parts: `claim_id, decision, expires_str, provided_sig = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex; if not, return invalid
- [x] Validate decision is exactly "approve" or "reject"; if not, return invalid
- [x] Validate expires_str is 1-12 digits using regex `^\d{1,12}$`; if not, return invalid
- [x] Parse expires_str as integer; handle any ValueError by returning invalid
- [x] Validate provided_sig is exactly 64 lowercase hex characters using regex `^[0-9a-f]{64}$`; if not, return invalid

## Step 4: Implement check_token() - signature verification
- [x] Build the payload from the first three parts: `f"{claim_id}.{decision}.{expires_str}"`
- [x] Compute the expected signature: `expected_sig = sign(payload, key)`
- [x] Compare signatures using `hmac.compare_digest(provided_sig, expected_sig)` (never `==`)
- [x] If signatures don't match, return `("invalid", "", "")`

## Step 5: Implement check_token() - expiry check
- [x] Check if `now >= expires_at` (note: at the expiry time means expired)
- [x] If expired, return `("expired", claim_id, decision)`
- [x] Otherwise, return `("ok", claim_id, decision)`

## Step 6: Implement record_decision()
- [x] Remove the `raise NotImplementedError` line from `record_decision()`
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Get the row count: `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Ensure no commit() call is present

## Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` and verify all 8 tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run `uv run approvals.py list` and verify it shows a waiting claim with links
- [x] Run `uv run approvals.py decide "<approve link>"` and verify "Decision recorded: approved"
- [x] Run the same decide command again and verify "Decision already recorded"
- [x] Run `uv run check.py` and verify all checks pass
