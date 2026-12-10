# Module 3a — Requirements Questions

## Student's answers

All recommended options (A) accepted.

1. **Empty claims list:** Return an empty JSON array `[]` (not an error).
2. **Amount format:** Return as a number (integer or float) with description "amount in rupees".
3. **Missing CSV file:** Raise an error explaining the file is missing.
4. **Date format:** Keep as `YYYY-MM-DD` string format.
5. **Authentication description:** Yes, explain in the tool description that it uses the authenticated employee's identity automatically.

## Assumptions

- The CSV has columns: `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on`
- "Newest first" means sorted by `submitted_on` descending
- Returns ALL claims for an employee (all statuses)
- Each claim becomes a JSON object with all fields
- CSV is well-formed (no missing required values)
- Follows `search_handbook` pattern: `@mcp.tool()`, logs to stderr, returns JSON string
- Unknown employees (no rows in CSV) get empty list `[]`
