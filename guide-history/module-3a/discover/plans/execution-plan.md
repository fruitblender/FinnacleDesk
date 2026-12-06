# Module 3a: Execution Plan

## Files to Change

**1. `finnacle_mcp_server/server.py`** (add ~50 lines)
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (enforces zero inputs)
- Add the tool function `get_my_expense_claims()` decorated with `@mcp.tool()`
- Inside the tool: read asker_id from context, raise error if None, load and filter CSV, sort by expense_date descending, return JSON

This is the only application code file that changes. The tool will be added after the comment "Module 3a: add the get_my_expense_claims tool below this line."

## Tests to Run

**1. `uv run pytest tests/test_module3a.py`**
- Runs seven locked tests covering tool existence, data isolation, sort order, field completeness, zero-input enforcement, missing asker errors, and empty results

**2. `uv run tools_check.py --as E017`**
- Calls the tool through the real MCP server as employee E017
- Should list only claim EXP-0033

**3. `uv run tools_check.py --as E012`**
- Calls the tool as employee E012
- Should list claims EXP-0031 and EXP-0027 in that order (newest first)

**4. `uv run check.py`**
- Runs code quality checks (ruff linting, no hardcoded keys, no print statements)

## What Will Not Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or the chat page (the tool works standalone; agent integration is Module 3b)
- No changes to `tests/test_module3a.py` (locked test file)
- No validation that asker_id matches a real employee in employees.csv (the tool simply filters claims by whatever ID is provided)
- No caching of CSV data (read fresh each call, following the simple pattern)
- No additional test files (the locked tests are sufficient for this module's scope)

## Work Summary

This is one unit of work: add a secure tool to the MCP server that reads expense claims from CSV and returns only the claims belonging to the authenticated employee. The tool follows the existing `search_handbook` pattern for FastMCP tool declaration, context access, input validation, and logging.
