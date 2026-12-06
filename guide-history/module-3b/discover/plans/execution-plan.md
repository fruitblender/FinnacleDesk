# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use a regex to find all staff IDs in the text (pattern `E\d{3}`, case-insensitive)
- If any staff ID found is not the asker's own ID (case-insensitive comparison), return `{"title": "Cannot access other employee data", "reason": "You can only view your own expense claims"}`
- Otherwise return `None`

### 2. `agent.py`
Fill in `answer(session, text, asker_id)`:
- Define a `State` TypedDict with: conversation, ai_calls, reply, steps, input_tokens, output_tokens, total_tokens, tool_results
- Create a `StateGraph` with two nodes: `model_step` and `tool_step`
- **model_step**: calls `list_tools()` once, then `call_model()` with the conversation; appends the model's Content to conversation; increments ai_calls; adds token counts; extracts reply text; appends an `ai_step()` to steps
- **tool_step**: calls each tool the model requested using `call_tool()`; collects results; appends `tool_reply()` to conversation; appends tool results to tool_results list; appends a `tool_step()` for each tool to steps
- **Routing edge** (`should_continue`): if the model asked for tools AND ai_calls < MAX_AI_CALLS, return "tool_step"; otherwise return END
- Set entry point to "model_step"
- Compile and invoke with initial state
- Return the final state as a dict

## Tests to Write
No new test files needed. The locked test file `tests/test_module3b.py` already covers:
- Guard refuses other employee IDs (uppercase and lowercase)
- Guard allows asker's own ID or no ID
- Agent calls tools and returns reply
- Steps are in order (ai, tool, ai)
- Tokens are summed
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

## What I Will Not Do
- Change `handler.py`, `model_tools.py`, `mcp_runtime.py`, or `tests/test_module3b.py` (they are given)
- Add conversation memory across messages
- Add a mechanism to ask clarifying questions back to the user
- Add an allow-list configuration file
- Add any new dependencies (LangGraph 1.2.16 is already in pyproject.toml)

## Work Units
This is one unit of work: fill two functions in two files, both part of the same feature (guard + agent for safe tool-calling).

