# Module 5: Requirements Verification Questions

## Questions

### 1. Token expiry timestamp precision
The token format includes an expiry as "seconds since 1970, UTC". Should we validate that this is a reasonable timestamp (e.g., between year 2000 and year 2100), or accept any string of 1-12 digits as the docstring specifies?

**Options:**
- A. Accept any 1-12 digit string that parses as an integer (matches the test's expectation)
- B. Validate that the timestamp is reasonable (e.g., between 946684800 and 4102444800)
- C. Only validate that it's digits, don't parse as integer
- D. Other (please describe)

**Recommended:** A

[Answer]: A

---

### 2. Claim ID format validation
The docstring says "claim IDs look like EXP-0035". Should we enforce a strict pattern (e.g., exactly "EXP-" followed by digits), or accept any claim ID that starts with "EXP-"?

**Options:**
- A. Strict: EXP- followed by one or more digits only (e.g., `^EXP-\d+$`)
- B. Relaxed: EXP- followed by any characters except dots (since dots are delimiters)
- C. Very strict: EXP- followed by exactly four digits
- D. Other (please describe)

**Recommended:** A

[Answer]: A

---

### 3. Decision value validation
The token includes a decision that must be "approve" or "reject". Should we validate this in `check_token()`, or assume `approvals.py` only creates valid values?

**Options:**
- A. Validate: reject tokens with decisions other than "approve" or "reject"
- B. Trust: assume the decision is valid if the signature matches
- C. Validate only the form (non-empty, no special characters)
- D. Other (please describe)

**Recommended:** A

[Answer]: A

---

### 4. Whitespace handling in tokens
Should `check_token()` strip leading/trailing whitespace from the token before processing, or treat whitespace as making the token invalid?

**Options:**
- A. Strip whitespace: accept " token " as equivalent to "token"
- B. Reject whitespace: treat any leading/trailing space as invalid
- C. Strip only in links.py, since approvals.py already strips
- D. Other (please describe)

**Recommended:** C

[Answer]: C

---

### 5. Signature comparison error handling
When using `hmac.compare_digest()`, should we handle the case where the inputs might be of different lengths, or assume the form check ensures they're both 64 characters?

**Options:**
- A. Check form first: ensure both signature strings are exactly 64 hex chars before comparing
- B. Trust compare_digest: it handles different lengths safely
- C. Pad to equal length before comparing
- D. Other (please describe)

**Recommended:** A

[Answer]: A

---

### 6. Database transaction isolation in record_decision()
The function must not commit, but should it do any transaction control (BEGIN, ROLLBACK), or leave that entirely to `approvals.py`?

**Options:**
- A. No transaction control: just execute the UPDATE and return the row count
- B. Use savepoints for safety
- C. Check the isolation level
- D. Other (please describe)

**Recommended:** A

[Answer]: A

---

## Assumptions

1. **Error handling**: Since the tests and given code don't show exceptions being raised from `links.py` functions (except NotImplementedError), we'll return error indicators ("invalid", "expired", False) rather than raising exceptions.

2. **Empty string handling**: For invalid tokens, we return `("invalid", "", "")` as specified in the docstring.

3. **UTF-8 encoding**: The `sign()` docstring specifies "payload (as UTF-8)", so we'll encode strings as UTF-8 before hashing.

4. **Case sensitivity**: The signature should be "64 lower-case hexadecimal characters" as the docstring specifies, and we'll validate this in the form check.

5. **Exact status match**: The guarded UPDATE will check `status = 'manager_review'` exactly, as specified in the rules.

6. **Row count interpretation**: SQLite's `cursor.rowcount` for UPDATE returns the number of rows changed, which is 1 if the update succeeded (first click) or 0 if the WHERE clause didn't match (already decided).
