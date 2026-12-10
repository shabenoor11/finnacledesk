# Module 4 Code Generation Plan

## Implementation steps for `decide_claim()` in `claim_rules.py`

- [x] **Step 1:** Parse the expense date from string to `datetime.date` using `date.fromisoformat(claim["expense_date"])`.

- [x] **Step 2:** Build the duplicate detection set. Normalize each earlier claim's vendor (uppercase, collapse whitespace with `" ".join(vendor.upper().split())`), then create a set of `(normalized_vendor, expense_date)` tuples.

- [x] **Step 3:** Check FIN-001 (meal limit). Get the limit for the employee's grade from `rules["meal_limit"].get(claim["grade"])`. If the grade is not in the dict, the check fails. Otherwise, compare `claim["amount"] <= limit`. Build the check dict with `rule_id="FIN-001"`, `name="Meal limit by grade"`, `checked=` a human-readable string like `"₹2,500 against limit ₹2,500 for grade 3"` or `"grade '' has no limit on file"`, and `passed=True/False`.

- [x] **Step 4:** Check FIN-003 (30-day deadline). Calculate `age_days = (today - expense_date).days`. Compare `age_days <= rules["max_age_days"]`. Build the check dict with `rule_id="FIN-003"`, `name="30-day deadline"`, `checked=` a string like `"31 days old, deadline is 30 days"` or `"29 days old, within 30-day deadline"`, and `passed=True/False`.

- [x] **Step 5:** Check FIN-008 (duplicate). Normalize the claim's vendor the same way as step 2. Check if `(normalized_vendor, expense_date)` is in the set. Build the check dict with `rule_id="FIN-008"`, `name="Duplicate check"`, `checked=` a string like `"vendor 'CAFE AROMA' on 2026-12-07: duplicate found"` or `"vendor 'CAFE AROMA' on 2026-12-07: no duplicate"`, and `passed=True/False`.

- [x] **Step 6:** Decide the outcome based on the three checks. If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}}`. Else if FIN-003 failed (late), return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`. Else if all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`. Otherwise (FIN-001 failed), return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`.

- [x] **Step 7:** Run `uv run pytest tests/test_module4.py` and verify all tests pass.

- [ ] **Step 8:** Run `uv run pytest` and verify all earlier tests still pass (regression check).

- [ ] **Step 9:** Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, and verify it approves with AUTO-001.

- [ ] **Step 10:** Run `uv run check.py` and verify every line passes (ruff format, ruff check, type check).

## Why this order

1-2. **Setup:** Parse the date and build the duplicate set before the checks, so they're ready to use.

3-5. **Three checks in order:** FIN-001, FIN-003, FIN-008, as specified in the requirements. All three run even if one fails, to provide a complete audit trail.

6. **Decide:** The logic follows the docstring exactly: duplicate wins over deadline, deadline wins over approval, only claims passing all three are approved, anything else goes to manager review.

7-10. **Verification:** Unit tests first (the new function), then regression (earlier modules), then integration (the full flow with a real receipt), then style and safety checks.

## Notes

- **Vendor normalization:** `" ".join(vendor.upper().split())` handles multiple spaces, leading/trailing spaces, and tabs/newlines in one go. `split()` with no arguments splits on any whitespace and removes empty strings.

- **Human-readable "checked" strings:** These help with debugging and auditing. For example, `"₹2,501 against limit ₹2,500 for grade 3"` immediately shows why the check failed.

- **Date arithmetic:** `(today - expense_date).days` gives the age in whole days. This is correct: a claim from today is 0 days old, yesterday is 1 day old, etc.

- **Decision priority:** The if-elif chain in step 6 implements the priority: duplicate > deadline > all-pass > manager_review.
