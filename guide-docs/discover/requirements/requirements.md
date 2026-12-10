# Module 3a Requirements: The Expense Claims Tool

## Goal

Add the first tool for private employee data to the MCP server. The `get_my_expense_claims` tool returns an employee's own expense claims, newest first. The critical security requirement: an employee must never see another employee's claims, so the tool learns who is asking from the system (the `_meta` field), never from the AI model.

## Functional Requirements

### FR1: Return only the authenticated employee's claims

`get_my_expense_claims` reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. It filters `data/expense_claims.csv` to rows where `employee_id` matches the asker, and returns them as a JSON array of objects, sorted by `submitted_on` date descending (newest first).

Each claim object has 9 fields: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount` (as a number in rupees), `status`, `decided_by`, `submitted_on` (dates as `YYYY-MM-DD` strings).

If the employee has no claims, return `[]`. If the CSV file is missing or unreadable, raise an error.

**Tested by:** `test_an_employee_sees_only_their_own_claims()`, `test_claims_come_newest_first()`, `test_each_claim_has_the_described_fields()`, `test_an_unknown_employee_gets_no_claims()`

---

### FR2: Accept zero inputs

The tool takes NO parameters. The input schema is a Pydantic model with no fields (empty `properties`). This prevents the AI model from specifying an employee ID in the tool arguments, forcing it to use only the authenticated identity.

The tool's docstring explains to the model that it "returns your expense claims" and "takes no input" and "uses your authenticated employee identity automatically."

**Tested by:** `test_the_tool_takes_no_inputs()` verifies `inputSchema` has no properties

---

### FR3: Refuse calls with no authenticated identity

If `ctx.request_context.meta` has no `asker_id` attribute (returns `None`), raise an error with a message that includes the word "asker" (e.g., "No asker_id provided in request metadata"). The MCP framework will convert this to an error result.

**Tested by:** `test_a_call_with_no_asker_is_refused()` calls the tool without `_meta` and checks the error mentions "asker"

---

## Guardrails

**G1: Employee identity comes from the system, never from the model**  
The tool has zero input parameters. `asker_id` is read from `ctx.request_context.meta`, which `mcp_runtime.py` sets from the desk's trusted `asker` parameter. The AI model writes tool arguments but cannot write `_meta`, so it cannot impersonate another employee. This protects the finance team's most critical requirement: privacy of expense data.

**G2: No output to stdout**  
All logging uses `logger.info()` which writes to stderr. The MCP server communicates over stdout using JSON-RPC, so any stray print statement would break the protocol and crash the connection. Following the `search_handbook` pattern ensures this.

**G3: No changes to given files**  
Only `finnacle_mcp_server/server.py` changes (adding one tool below the existing marker comment). The locked test file, `mcp_runtime.py`, and CSV data files remain unchanged.

---

## How Each Requirement is Tested

- **FR1:** Four tests verify that E017 gets only EXP-0033, E012 gets EXP-0031 and EXP-0027 in that order (newest first), each claim has the 8 required fields with correct date format, and E999 gets an empty list.
- **FR2:** One test calls `list_tools()` and checks the tool's `inputSchema.properties` is empty or missing.
- **FR3:** One test calls the tool with no `_meta` and verifies `isError=True` and the error message contains "asker".
- **End-to-end:** `tools_check.py --as E017` and `--as E012` verify the tool via the full MCP protocol, and `uv run check.py` confirms all system checks pass.
