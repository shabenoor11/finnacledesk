# Requirements verification questions

## Question 1: Order of duplicate vs deadline checks
When a claim is both a duplicate (FIN-008) and past the deadline (FIN-003), which refusal reason should win?

**A.** FIN-008 (duplicate) takes priority and is returned as `decided_by`.  
**B.** FIN-003 (deadline) takes priority and is returned as `decided_by`.  
**C.** Either is acceptable as long as the decision is "refused".  
**D.** Other (please describe)

**Recommended:** A — The docstring says "refused if a duplicate, else FIN-003 if past the deadline", which means duplicates are checked first. The locked test `test_a_duplicate_wins_over_the_deadline` confirms this.

[Answer]:

## Question 2: Vendor normalization details
When normalizing vendor names to find duplicates (ignoring capitals and extra spaces), should we:

**A.** Convert to uppercase, then collapse all runs of whitespace (including leading/trailing) to a single space.  
**B.** Convert to lowercase, then collapse all runs of whitespace to a single space.  
**C.** Strip leading/trailing spaces, convert case, then collapse internal whitespace runs.  
**D.** Other (please describe)

**Recommended:** A or B (both work identically for comparison). The locked test shows `"Cafe  Aroma "` matching `"CAFE AROMA"`, so we need to handle multiple spaces and trailing spaces, plus case-insensitive comparison.

[Answer]:

## Question 3: Date comparison for the 30-day deadline
For FIN-003, a claim is at most `max_age_days` old if:

**A.** `(today - expense_date).days <= max_age_days` (so 30 days passes, 31 fails).  
**B.** `expense_date >= today - timedelta(days=max_age_days)` (equivalent to A).  
**C.** Other (please describe)

**Recommended:** A or B (they're equivalent). The locked test confirms: with `today = 2026-12-09` and `max_age_days = 30`, an expense on `2026-11-09` (exactly 30 days old) passes, and `2026-11-08` (31 days old) fails.

[Answer]:

## Question 4: What to report in the "checked" field
Each check's `"checked"` field should contain:

**A.** A human-readable description of what values were compared (e.g., "₹2,600 against limit ₹2,500 for grade 3").  
**B.** A minimal statement like "amount vs limit" or "date vs deadline".  
**C.** The actual values only (e.g., "2600, 2500").  
**D.** Other (please describe)

**Recommended:** A — The locked test `test_each_check_says_what_was_compared` asserts that `check["checked"]` is truthy (non-empty) and meaningful. A human-readable description helps with auditing and debugging.

[Answer]:

## Question 5: Manager review for unknown grades
When a grade is not in the meal_limit dictionary (e.g., grade is `""` or `"4"`):

**A.** The FIN-001 check is marked as `passed: False` and the decision is "manager_review".  
**B.** The FIN-001 check is marked as `passed: True` but the decision is still "manager_review" because we can't verify the limit.  
**C.** Other (please describe)

**Recommended:** A — The docstring says "anything not clearly fine goes to manager_review", and the locked test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `decision == "manager_review"`. The check should fail because we can't confirm the claim is within the limit.

[Answer]:

## Question 6: Over-limit claims
When a claim exceeds the meal limit for the employee's grade:

**A.** The decision is "manager_review" with `decided_by = ""` (not "refused"), as stated in the docstring.  
**B.** The decision is "refused" with `decided_by = "FIN-001"`.  
**C.** Other (please describe)

**Recommended:** A — The docstring explicitly says "otherwise 'manager_review' with decided_by '' (for example over the meal limit)". The locked test `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` confirms this: we expect `("manager_review", "")`.

[Answer]:

---

## Assumptions

1. **The three checks always run, in order:** Even if FIN-001 fails (over limit), we still run FIN-003 and FIN-008 and report all three in the `checks` list. This provides a complete audit trail.

2. **Date parsing:** The `expense_date` arrives as a string in "YYYY-MM-DD" format and must be parsed with `datetime.date.fromisoformat()`.

3. **Empty earlier_claims:** If `earlier_claims` is empty, FIN-008 (duplicate check) automatically passes.

4. **Return structure:** The function always returns a dict with keys `"decision"`, `"decided_by"`, and `"checks"` (a list of dicts, each with `"rule_id"`, `"name"`, `"checked"`, and `"passed"`).

5. **Rule names:** The `"name"` field in each check is a short human-readable label (e.g., "Meal limit by grade", "30-day deadline", "Duplicate check").
