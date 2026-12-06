# Code Generation Plan - Module 3b

## Step 1: Implement guard.py
- [x] Import `re` for regex pattern matching
- [x] Define the staff ID pattern: `E\d{3}` (letter E followed by exactly 3 digits)
- [x] In `refusal_for()`:
  - [x] Use `re.findall()` with case-insensitive flag to find all staff IDs in the text
  - [x] Convert asker_id to uppercase for comparison
  - [x] Check if any found ID (uppercased) is different from the asker's ID
  - [x] If yes, return `{"title": "Cannot access other employee data", "reason": "You can only view your own expense claims"}`
  - [x] Otherwise return `None`

## Step 2: Implement agent.py - State definition
- [x] Import `TypedDict` from `typing`
- [x] Import `StateGraph`, `END` from `langgraph.graph`
- [x] Import `Content` from `google.genai.types`
- [x] Import the helpers from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `State` TypedDict with fields:
  - [x] `conversation`: list of Content objects
  - [x] `ai_calls`: int
  - [x] `reply`: str
  - [x] `steps`: list of dicts
  - [x] `input_tokens`: int
  - [x] `output_tokens`: int
  - [x] `total_tokens`: int
  - [x] `tool_results`: list of dicts

## Step 3: Implement agent.py - model_step function
- [x] Define `async def model_step(state: State) -> State:`
- [x] Get the available tools once using `await list_tools(session)`
- [x] Call the model: `result = await call_model(state["conversation"], tools)`
- [x] Append the model's Content to conversation: `state["conversation"].append(result["content"])`
- [x] Increment `ai_calls` by 1
- [x] Add tokens to running totals
- [x] Store the reply text: `state["reply"] = result["text"]`
- [x] Append an ai_step to steps: `state["steps"].append(ai_step(state["ai_calls"], result))`
- [x] Return the updated state

## Step 4: Implement agent.py - tool_step function
- [x] Define `async def tool_step(state: State) -> State:`
- [x] Get the last message from conversation (the model's reply with tool calls)
- [x] Extract tool_calls from the last Content's parts
- [x] For each tool call:
  - [x] Call the tool: `result = await call_tool(session, call.name, call.args, asker_id)`
  - [x] Append to tool_results: `{"name": call.name, "data": result}`
  - [x] Append a tool_step to steps
  - [x] Collect the (call, result) tuple for tool_reply
- [x] Create the tool reply message: `tool_message = tool_reply(calls_and_results)`
- [x] Append tool_message to conversation
- [x] Return the updated state

## Step 5: Implement agent.py - routing edge function
- [x] Define `def should_continue(state: State) -> str:`
- [x] Get the last Content from conversation
- [x] Check if it has any tool calls (function_call parts)
- [x] If tool calls exist AND `state["ai_calls"] < MAX_AI_CALLS`:
  - [x] Return `"tool_step"`
- [x] Otherwise return `END`

## Step 6: Implement agent.py - answer function
- [x] Make `answer()` async (it already is in the stub)
- [x] Store `session` and `asker_id` in the function scope (closure) so nested functions can access them
- [x] Create the initial state dict with:
  - [x] `conversation` = `[types.Content(role="user", parts=[types.Part(text=text)])]`
  - [x] All counters and lists initialized to 0 or empty
- [x] Create the StateGraph: `graph = StateGraph(State)`
- [x] Add nodes: `graph.add_node("model_step", model_step)` and `graph.add_node("tool_step", tool_step)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return the final state as a plain dict (extract the fields)

## Step 7: Handle closure for session and asker_id
- [x] Since nested functions need access to `session` and `asker_id`, define the step functions inside `answer()` as nested functions, OR
- [x] Pass them through graph config using `app.ainvoke(initial_state, config={"configurable": {...}})`
- [x] Choose the nested function approach (simpler for this module)

## Step 8: Fix imports and type annotations
- [x] Ensure all imports are present at the top of `agent.py`
- [x] Verify `types.Content` and `types.Part` are imported correctly
- [x] Check that `State` TypedDict has all required fields

