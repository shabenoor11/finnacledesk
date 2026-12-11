# Module 5: Requirements

## Goal

Implement four functions in `links.py` that enable secure manager approval links with cryptographic signatures and atomic decision recording. These functions ensure that approval links cannot be forged or altered, and that only the first click on a link records a decision, even under concurrent access.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` computes an HMAC-SHA256 signature over the payload string (encoded as UTF-8) using the provided key, returning exactly 64 lowercase hexadecimal characters.

**Test:** `test_the_signature_is_hmac_sha256_in_hex()` verifies the signature matches the expected HMAC-SHA256 output for a known input, produces different outputs for different payloads or keys, and returns only hex characters.

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from FR1) of the first three parts joined by dots.

**Test:** `test_a_good_link_works()` verifies a token has the correct format (three dots separating four parts starting with the claim ID and decision) and passes validation.

### FR3: Token validation - form and signature
`check_token(token, key, now)` validates that:
- The token has exactly four dot-separated parts
- The claim ID matches the pattern `EXP-` followed by one or more digits
- The decision is exactly "approve" or "reject"
- The expiry is a 1-12 digit string that parses as an integer
- The signature is exactly 64 lowercase hexadecimal characters
- The signature matches the HMAC-SHA256 of the first three parts (compared using `hmac.compare_digest`)

Invalid tokens return `("invalid", "", "")`.

**Test:** `test_a_badly_formed_token_is_refused()` checks malformed tokens; `test_a_changed_letter_is_refused()` verifies that any character change invalidates the signature; `test_a_link_signed_with_another_key_is_refused()` ensures key verification works.

### FR4: Token validation - expiry
`check_token(token, key, now)` checks that the current time (now parameter) is strictly before the expiry timestamp. If now is at or after the expiry, return `("expired", claim_id, decision)`.

**Test:** `test_an_expired_link_is_refused()` verifies that tokens with expiry at or before `now` return "expired" status.

### FR5: First-click-wins decision recording
`record_decision(conn, claim_id, new_status)` atomically records a decision only if the claim's status is still `'manager_review'`. It executes one UPDATE statement with a WHERE clause that includes `status = 'manager_review'` and returns True if exactly one row was changed (first click) or False if zero rows were changed (already decided or not waiting).

**Test:** `test_the_first_click_records_the_decision()` verifies the first click sets status to "approved" and decided_by to "manager"; `test_a_second_click_changes_nothing()` confirms a second click with a different decision leaves the original unchanged; `test_a_claim_that_is_not_waiting_is_never_changed()` ensures claims not in manager_review status are untouched.

## Guardrails

### G1: Timing attack protection
Signature comparison must use `hmac.compare_digest`, never `==`, so that comparison time is constant regardless of how many characters match. This prevents attackers from using timing measurements to forge signatures character by character.

**Enforcement:** Code review during implementation. The rule explicitly prohibits `==` for signature comparison.

### G2: Race condition protection
Two simultaneous clicks on different links (Approve and Reject) must not both succeed. The database UPDATE uses `WHERE status = 'manager_review'` so only the first to execute will find a matching row. No read-then-write sequence is allowed.

**Enforcement:** The UPDATE statement's WHERE clause is checked during code review. The function uses `cursor.rowcount` to determine success. `approvals.py` wraps the call in `BEGIN IMMEDIATE` to prevent concurrent transactions.

### G3: Transaction boundary respect
`record_decision()` must never call `commit()`. Transaction management is `approvals.py`'s responsibility; our function just executes the UPDATE and returns whether it succeeded.

**Enforcement:** Code review verifies no commit call exists in `record_decision()`.

### G4: Key secrecy
The secret key must never be printed, logged, or committed to version control. The key lives in `data/approval.key`, which is already in `.gitignore`.

**Enforcement:** At Finish stage, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files (should find nothing) and verify `git check-ignore data/approval.key` confirms it's ignored.

## Out of Scope

- Web page implementation (given in `approval_pages.py`)
- Key generation and storage (given in `approvals.py`)
- Link expiry database management (given in `approvals.py`)
- Additional validation beyond the four functions' contracts
