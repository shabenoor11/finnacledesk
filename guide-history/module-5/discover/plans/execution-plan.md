# Module 5: Execution Plan

## Files to Change

### 1. `links.py` (modify)
Implement four functions that are currently raising `NotImplementedError`:

1. **`sign(payload: str, key: bytes) -> str`**
   - Use Python's `hmac` module with `hashlib.sha256`
   - Encode the payload string as UTF-8 bytes
   - Return the HMAC digest as 64 lowercase hexadecimal characters using `.hexdigest()`

2. **`make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
   - Join the first three parameters with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on this payload with the key
   - Return `payload.signature`

3. **`check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
   - Split the token by dots; expect exactly 4 parts
   - Validate each part's format (claim ID pattern, decision value, expiry digits, signature hex)
   - Recompute the signature using `sign()` on the first three parts
   - Compare signatures using `hmac.compare_digest()` (never `==`)
   - Check if `now >= expires_at` to determine expiry
   - Return `("ok", claim_id, decision)`, `("invalid", "", "")`, or `("expired", claim_id, decision)`

4. **`record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
   - Execute one UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use `cursor.rowcount` to check how many rows changed
   - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
   - Do not commit; `approvals.py` manages the transaction

## Tests to Run

### Unit tests (locked, don't modify)
- `uv run pytest tests/test_module5.py` — all 8 tests for the four functions
  - Signature correctness and uniqueness
  - Token format and validation
  - Altered tokens rejected
  - Wrong key rejected
  - Bad format rejected
  - Expiry check
  - First click wins
  - Second click rejected
  - Non-waiting claims unchanged

### Integration verification
- `uv run pytest` — all tests from earlier modules still pass
- `uv run approvals.py list` — shows waiting claims with links (file RC-10 as E013 if needed)
- `uv run approvals.py decide "<approve link>"` — first time prints "Decision recorded: approved", second time prints "Decision already recorded"
- `uv run check.py` — all checks pass

## What We Will Not Do

- Modify any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements in `links.py`
- Implement additional validation beyond what the docstrings specify
- Handle the web UI (already complete in `approval_pages.py`)
- Manage key generation or storage (handled by `approvals.py`)
- Create additional test files (the locked tests are sufficient)

## Implementation Order

1. Implement `sign()` first — it's used by both `make_token()` and `check_token()`
2. Implement `make_token()` — straightforward, uses `sign()`
3. Implement `check_token()` — most complex, includes form validation, signature verification, and expiry check
4. Implement `record_decision()` — database operation with atomic first-click-wins logic
5. Run the module tests to verify all functions work correctly
6. Run integration tests to ensure no regressions
