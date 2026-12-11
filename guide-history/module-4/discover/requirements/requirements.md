# Module 4 Requirements: Claim decision in code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate expense claims based on three financial rules. The decision must be made in plain Python code (no AI, no files, no database inside the function) so it cannot be fooled by text on a receipt.

## Functional requirements

### FR-1: Check the meal limit for the employee's grade (FIN-001)
The claim amount must be at or under the meal limit for the employee's grade. Limits are in the `rules["meal_limit"]` dict keyed by grade (e.g., `{"1": 1500.0, "2": 2000.0, "3": 2500.0}`).

- A claim at or under the limit passes this check.
- A claim over the limit fails and goes to manager review (not refusal).
- If the grade is not in the dict (empty string, or a grade with no limit), the check fails and the claim goes to manager review, because we can't verify it's within policy.

**Test:** `test_exactly_at_the_meal_limit_passes`, `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval`, `test_the_limit_depends_on_the_grade`, `test_no_known_limit_for_the_grade_goes_to_the_manager`.

### FR-2: Check the 30-day deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` days old. With `max_age_days = 30` and `today = 2026-12-09`, an expense on `2026-11-09` (30 days old) passes; `2026-11-08` (31 days) fails.

- Dates are compared as `datetime.date` objects, never as text.
- A claim past the deadline is refused with `decided_by = "FIN-003"`.

**Test:** `test_thirty_days_old_passes`, `test_thirty_one_days_old_is_refused_by_fin_003`.

### FR-3: Check for duplicates (FIN-008)
A claim is a duplicate if another claim from the same employee has the same vendor and expense date. Vendor names are compared ignoring case and extra whitespace: `"Cafe  Aroma "` matches `"CAFE AROMA"`.

- Build a set of normalized `(vendor, date)` pairs once from `earlier_claims` for fast lookup.
- A duplicate is refused with `decided_by = "FIN-008"`.
- If the claim is both a duplicate and past the deadline, duplicate wins (FIN-008 is checked after FIN-003 but takes priority in the final decision).

**Test:** `test_a_duplicate_is_refused_by_fin_008`, `test_same_vendor_on_another_day_is_not_a_duplicate`, `test_a_duplicate_wins_over_the_deadline`.

### FR-4: Return the decision and audit trail
The function returns a dict with:
- `"decision"`: `"approved"`, `"refused"`, or `"manager_review"`.
- `"decided_by"`: `"AUTO-001"` for approved, `"FIN-003"` or `"FIN-008"` for refused, `""` for manager review.
- `"checks"`: A list of three dicts, one per rule, in order (FIN-001, FIN-003, FIN-008). Each has:
  - `"rule_id"`: e.g., `"FIN-001"`
  - `"name"`: e.g., `"Meal limit by grade"`
  - `"checked"`: A human-readable string of what was compared, e.g., `"₹2,600 against limit ₹2,500 for grade 3"`
  - `"passed"`: `True` or `False`

**Test:** `test_a_claim_that_passes_all_three_rules_is_approved`, `test_each_check_says_what_was_compared`.

## Guardrails

**G-1: Pure function (no side effects)**  
`decide_claim()` must not call AI, read files, query a database, or access the system clock. Everything it needs arrives as arguments. This makes it easy to test and impossible to fool with text on a receipt.

**G-2: Fail safe**  
Anything not clearly fine goes to `"manager_review"`, never to `"approved"`. Examples: over the limit, no limit known for the grade, a grade not in the rules dict. Only claims that pass all three checks are approved automatically.

**G-3: Refusals stand**  
If a claim is refused by FIN-003 or FIN-008, that decision is final and cannot be overridden by later checks in `claim_decision.py`.

**G-4: Date comparison**  
Dates must be compared as `datetime.date` objects, not as strings. String comparison would put "2026-02-15" before "2026-11-09" lexicographically, which is wrong.

**G-5: Duplicate detection**  
Vendor normalization (uppercase, collapsed whitespace) prevents trivial bypasses like adding extra spaces or changing case. The set-based lookup is fast even with many earlier claims.

## How each requirement will be tested

| Requirement | Test |
|-------------|------|
| FR-1 (meal limit) | Locked tests cover: at the limit, over by 1 rupee, different grades, unknown grade. |
| FR-2 (deadline) | Locked tests cover: 30 days (pass), 31 days (refuse). |
| FR-3 (duplicate) | Locked tests cover: exact duplicate with normalized vendor, same vendor on different day (not a duplicate), duplicate winning over deadline. |
| FR-4 (return shape) | Locked test checks all three rule_ids in checks, and that each check has a truthy "checked" field and a boolean "passed". |
| G-1 (pure function) | The function signature has no optional defaults; all context arrives as arguments. The locked tests call it with controlled inputs and no setup. |
| G-2 (fail safe) | Locked tests confirm over-limit and unknown-grade both go to manager_review, not approval. |
| G-3 (refusals stand) | The locked test suite and the integration test (`uv run ask.py`) verify refusals are honored. |
| G-4 (date comparison) | The function uses `datetime.date.fromisoformat()` to parse the expense_date string and compares dates with arithmetic. |
| G-5 (duplicate detection) | The locked test with `"Cafe  Aroma "` vs `"CAFE AROMA"` confirms normalization works. |

The module passes when `uv run pytest tests/test_module4.py` passes, all earlier tests still pass, the integration test with RC-14 approves automatically, and `uv run check.py` passes every line.
