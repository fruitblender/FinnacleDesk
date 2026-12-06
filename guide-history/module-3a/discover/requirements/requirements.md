# Module 3a: Requirements

## Goal

Add a secure tool to the MCP server that returns an employee's own expense claims. The tool enforces data privacy: an employee sees only their own claims, never another person's, regardless of how the AI model phrases the request.

## Functional Requirements

**FR1: Personal claims retrieval**
The tool `get_my_expense_claims` returns all expense claims for the employee who is asking, sorted by expense date with newest first. Each claim includes eight fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer rupees), status (string like "approved" or "pending"), and submitted_on (YYYY-MM-DD). An employee with no claims receives an empty list.

**Test:** Call the tool as E017; it returns only EXP-0033. Call as E012; it returns EXP-0031 and EXP-0027 in that order. Call as E999 (unknown employee); it returns an empty list.

**FR2: Zero-input design**
The tool accepts no parameters. The AI model cannot specify which employee's claims to retrieve, so it has no way to request another person's data.

**Test:** The tool's input schema has no properties. A call to `list_tools` shows an empty `properties` object for this tool.

**FR3: System-provided identity**
The tool reads the asker's employee ID from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. The model never sees or controls this value.

**Test:** The tool's code uses `getattr(ctx.request_context.meta, "asker_id", None)` and has no parameter for employee ID.

## Guardrails

**GR1: Refuse unauthenticated calls**
If the request's `_meta` has no `asker_id`, the tool raises an error containing the word "asker" so the agent understands authentication is required. The tool must not return any claims when the caller is unknown.

**Enforcement:** Check if `asker_id` is `None`; if so, raise an exception with a message like "Authentication required: no asker provided". A Pydantic model enforces that the tool has zero input fields, so the model cannot inject an asker_id as an argument.

**Test:** Call the tool with no `_meta.asker_id`; the result has `isError=True` and the message contains "asker".

**GR2: Isolate employee data**
The tool filters the expense claims CSV to match only the asker's employee_id. No query parameter or model argument can override this filter.

**Enforcement:** Read the CSV, filter rows where `employee_id == asker_id`, and return only those rows. The filter logic is inside the tool's code, not influenced by any input.

**Test:** Every claim returned by `get_my_expense_claims` for E017 has `employee_id == "E017"`; no claim from E012 or any other employee appears.

**GR3: Output-only communication**
The MCP server communicates over standard output, so the tool logs to standard error only. A single print to stdout breaks the protocol and makes all tools unreachable.

**Enforcement:** Use Python's `logging` module with `logger.info()`, which writes to stderr by default. Never call `print()` in the tool's code.

**Test:** Run the tool and check that the MCP client receives a valid JSON response (not a protocol error). Run `uv run check.py`, which verifies no print statements exist in the server file.

## How Requirements Will Be Tested

1. **Unit tests**: `pytest tests/test_module3a.py` runs seven tests covering tool existence, data isolation, sort order, field presence, zero inputs, missing asker errors, and empty results.

2. **Manual tool checks**: `tools_check.py --as E017` and `--as E012` call the tool through the real MCP server and print the claims, confirming that each employee sees only their own.

3. **Code quality**: `check.py` runs ruff linting and verifies no hardcoded secrets or print statements are in the code.

4. **Checklist review**: Each requirement maps to a checklist item in `checklists/module-3a.md`, verified before moving to the next stage.
