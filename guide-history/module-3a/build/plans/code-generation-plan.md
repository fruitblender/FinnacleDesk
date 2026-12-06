# Module 3a: Code Generation Plan

## Steps

- [x] **Step 1:** Add the import for csv module at the top of `finnacle_mcp_server/server.py` (after the existing imports)

- [x] **Step 2:** Define `GetMyExpenseClaimsInput` as an empty Pydantic BaseModel (no fields) to enforce zero inputs for the tool

- [x] **Step 3:** Write the `get_my_expense_claims()` function with the `@mcp.tool()` decorator, taking only `ctx: Context` as parameter (no other parameters)

- [x] **Step 4:** Write the tool's docstring describing what it returns: a JSON list of claims with eight fields (claim_id, employee_id, expense_date as YYYY-MM-DD, vendor, category, amount in rupees as integer, status as string like "approved" or "pending", submitted_on as YYYY-MM-DD), that it takes no input, and that it returns the authenticated employee's claims newest first

- [x] **Step 5:** Inside the tool function, call `asker_id_from(ctx)` to get the employee ID from the request metadata

- [x] **Step 6:** Check if asker_id is None; if so, raise an exception with message "Authentication required: no asker provided"

- [x] **Step 7:** Log the tool call with `logger.info()` including the asker_id (write to stderr only, no print statements)

- [x] **Step 8:** Read `data/expense_claims.csv` using Python's csv.DictReader, building a list of claim dictionaries

- [x] **Step 9:** Filter the claims list to include only rows where `employee_id == asker_id`

- [x] **Step 10:** Convert the amount field from string to integer for each claim

- [x] **Step 11:** Sort the filtered claims by expense_date descending (newest first)

- [x] **Step 12:** Return the sorted claims as JSON using `json.dumps()` with `ensure_ascii=False`

## Pattern Being Followed

This tool follows the same structure as `search_handbook`:
- Empty Pydantic input model for validation
- `@mcp.tool()` decorator
- Descriptive docstring for the AI model
- Read asker from `ctx` using `asker_id_from()`
- Log the call to stderr with `logger.info()`
- Return JSON string with `json.dumps(..., ensure_ascii=False)`

The key difference is that this tool reads CSV data and enforces data isolation by filtering on asker_id.
