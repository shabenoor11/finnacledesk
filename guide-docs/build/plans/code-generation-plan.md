# Module 3a Code Generation Plan

## Adding `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`

- [ ] **Step 1:** Import `csv` module at the top (add to existing imports).
- [ ] **Step 2:** Define `GetMyExpenseClaimsInput` Pydantic model with no fields (empty class body, just `pass`). This validates that the tool receives no arguments.
- [ ] **Step 3:** Add `@mcp.tool()` decorator for the new tool function.
- [ ] **Step 4:** Define function signature: `def get_my_expense_claims(ctx: Context) -> str:`. No other parameters because the tool takes no inputs.
- [ ] **Step 5:** Write comprehensive docstring for the AI model explaining:
   - What it returns: "your expense claims"
   - Format: "JSON array of claim objects"
   - Fields: list all 9 fields with their types (dates as YYYY-MM-DD, amounts in rupees)
   - No input required: "Takes no input. Uses your authenticated employee identity automatically."
- [ ] **Step 6:** Read the asker: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`.
- [ ] **Step 7:** If `asker_id is None`, raise `ValueError("No asker_id provided in request metadata")`.
- [ ] **Step 8:** Log the call: `logger.info("get_my_expense_claims called by %s", asker_id)`.
- [ ] **Step 9:** Open and read `data/expense_claims.csv` using `csv.DictReader`. Use `Path(__file__).parent.parent / "data" / "expense_claims.csv"` for the path to work from the MCP server's directory.
- [ ] **Step 10:** Filter rows where `row["employee_id"] == asker_id`, collecting them into a list.
- [ ] **Step 11:** Sort the filtered list by `submitted_on` descending (newest first): `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`.
- [ ] **Step 12:** Convert each claim's `amount` field from string to float: `float(row["amount"])`.
- [ ] **Step 13:** Build the result list with all 9 fields per claim (keep all fields from CSV).
- [ ] **Step 14:** Return `json.dumps(claims, ensure_ascii=False)`.

**Why this approach:**
- **Empty Pydantic model** enforces zero inputs at the type level
- **Reading from `_meta`** ensures the identity comes from the system, not the model's arguments
- **ValueError with "asker"** satisfies the test that checks the error message
- **csv.DictReader** gives us dict objects we can filter and transform easily
- **Sorting in Python** after filtering is simpler than trying to sort during read
- **Path relative to `__file__`** ensures the CSV is found regardless of where the MCP server process runs from
- **Logging to stderr** via `logger.info()` follows the MCP protocol (stdout is reserved for JSON-RPC messages)

---

## Testing Strategy

After implementing:
1. Run `uv run pytest tests/test_module3a.py` to verify all 7 tests pass
2. Run `uv run tools_check.py --as E017` to see the tool in action with E017's data
3. Run `uv run tools_check.py --as E012` to verify E012 sees their 2 claims in correct order
4. Run `uv run check.py` to ensure system-wide checks pass
