# Module 3a Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py` — Add `get_my_expense_claims` tool

**What:** Add one new MCP tool function that reads and filters expense claims.  
**How:** Follow the `search_handbook` pattern exactly:
1. Create a Pydantic model with no fields to validate the (empty) input
2. Define the tool function with `@mcp.tool()` decorator
3. Add a comprehensive docstring for the AI model describing what it returns and that it takes no input
4. Read `asker_id` from `ctx.request_context.meta` using `getattr()`
5. If no asker, raise ValueError with "asker" in the message
6. Read `data/expense_claims.csv` using Python's `csv.DictReader`
7. Filter to rows where `employee_id == asker_id`
8. Sort by `submitted_on` descending (newest first)
9. Convert each row to a dict, converting `amount` from string to int/float
10. Return as JSON string using `json.dumps(..., ensure_ascii=False)`
11. Log the call to stderr with `logger.info()`

**Why this order:** This is the only file that changes, and it's one self-contained function. The pattern is proven by `search_handbook`, so follow it exactly.

---

## Tests to Run

No new test files. All tests are in the locked `tests/test_module3a.py`. I will run:
- `uv run pytest tests/test_module3a.py` to verify all 7 tests pass
- `uv run tools_check.py --as E017` to verify E017 sees only EXP-0033
- `uv run tools_check.py --as E012` to verify E012 sees only their two claims
- `uv run check.py` to verify all system checks pass

---

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, `main.py`, or any existing files except `server.py`
- No changes to `tests/test_module3a.py` (locked)
- No new test files (the existing tests are comprehensive)
- No changes to CSV data files
- No integration with the chat page yet (that's Module 3b when the agent is built)
- No caching of CSV reads (out of scope for this module)
- No validation of CSV data format beyond basic error handling
- No new dependencies (use only stdlib `csv` and existing imports)

---

## Units of Work

This is **one unit of work**: add one tool function to the MCP server. The tool is self-contained and can be tested independently through the MCP protocol before any agent integration.

**Implementation steps:**
1. Define empty Pydantic input model
2. Write tool function with decorator and docstring
3. Read asker_id and validate it exists
4. Read and filter CSV
5. Sort by date descending
6. Return as JSON
7. Run tests and verify all pass
