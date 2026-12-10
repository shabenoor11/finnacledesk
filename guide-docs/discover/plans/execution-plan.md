# Module 4 Execution Plan

## Files to change

### 1. `claim_rules.py` — Fill in `decide_claim()`
Replace the `raise NotImplementedError` with the implementation of the three rules:
1. Check FIN-001 (meal limit by grade)
2. Check FIN-003 (30-day deadline)
3. Check FIN-008 (duplicate detection)
4. Decide: approved if all pass, refused if FIN-008 or FIN-003 fails, manager_review otherwise
5. Return the decision dict with checks

**Why this file:** The function signature and docstring are already here. The contract is defined.

## Tests to write

No new tests. The locked test suite `tests/test_module4.py` covers all three rules and edge cases.

If I find a gap during implementation (unlikely, the locked tests are thorough), I can add an extra test in `tests/test_module4_extra.py`, but I will not change the locked file.

## Tests to run

1. **Unit tests:** `uv run pytest tests/test_module4.py` (the new function)
2. **Regression tests:** `uv run pytest` (all modules, to ensure nothing broke)
3. **Integration test:** `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` (should approve with AUTO-001)
4. **Style and safety:** `uv run check.py` (ruff format, ruff check, type check)

## What I will not do

- Change `claim_decision.py`, `tests/test_module4.py`, or any other given file.
- Add AI calls, file I/O, database queries, or clock access inside `decide_claim()`.
- Approve claims that are over the limit or have an unknown grade (they go to manager review).
- Write more than one function (just fill in `decide_claim()`; no helper functions unless the logic becomes unreadable, which is unlikely for three simple checks).

## Summary

This is a one-file, one-function change. The implementation is straightforward:
- Parse the expense date as a `datetime.date`
- Build a set of normalized (vendor, date) pairs from earlier_claims
- Run the three checks in order, recording each result
- Decide based on the checks: approved if all pass, refused if duplicate or late, manager_review otherwise

The locked tests define the behavior completely, so there's no ambiguity about what "passes" means.
