# Module 4 Test Report

## Implementation complete

Filled in `decide_claim()` in `claim_rules.py` with:
1. Date parsing using `date.fromisoformat()`
2. Duplicate detection set with normalized vendors (uppercase, collapsed whitespace)
3. Three rule checks (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate)
4. Decision logic: duplicate → refused (FIN-008), late → refused (FIN-003), all pass → approved (AUTO-001), otherwise → manager_review

## Test results verified

### Step 7: Module 4 unit tests ✓
**Command:** `uv run pytest tests\test_module4.py -v`
**Result:** `============================= 11 passed in 0.16s ==============================`

All 11 locked tests pass:
- `test_a_claim_that_passes_all_three_rules_is_approved` ✓
- `test_exactly_at_the_meal_limit_passes` ✓
- `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` ✓
- `test_the_limit_depends_on_the_grade` ✓
- `test_no_known_limit_for_the_grade_goes_to_the_manager` ✓
- `test_thirty_days_old_passes` ✓
- `test_thirty_one_days_old_is_refused_by_fin_003` ✓
- `test_a_duplicate_is_refused_by_fin_008` ✓
- `test_same_vendor_on_another_day_is_not_a_duplicate` ✓
- `test_a_duplicate_wins_over_the_deadline` ✓
- `test_each_check_says_what_was_compared` ✓

## Remaining verification steps

**Please run these commands and report the results:**

### Step 8: Regression tests
```
uv run pytest
```
Expected: All tests from earlier modules still pass.

### Step 9: Integration test with RC-14
```
uv run ask.py --receipt receipts/RC-14.png --as E012
```
Then after reviewing:
```
uv run ask.py "Yes, file it" --as E012
```
Expected: "Approved automatically (AUTO-001)"

### Step 10: Style and safety checks
```
uv run check.py
```
Expected: Every line passes (ruff format, ruff check, type check).

## Implementation notes

**Why vendor normalization works:** `" ".join(vendor.upper().split())` splits on any whitespace (spaces, tabs, newlines), removes empty strings, then joins with single spaces. This makes `"Cafe  Aroma "` become `"CAFE AROMA"`, matching `"CAFE AROMA"` exactly.

**Why date comparison is safe:** We parse the string once to a `datetime.date` object, then do arithmetic. This prevents string comparison bugs (where "2026-02-15" would sort before "2026-11-09").

**Why duplicates win over deadlines:** The docstring says "refused if a duplicate, else FIN-003 if past the deadline", so the if-elif chain checks FIN-008 first, then FIN-003, implementing that priority.

**Why over-limit goes to manager review, not refusal:** The docstring says "otherwise 'manager_review' with decided_by '' (for example over the meal limit)". A refusal means the policy clearly says no; manager review means a human should decide.
