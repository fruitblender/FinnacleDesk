# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that uses a tool-calling loop: the model decides which tool to call, the desk calls it, and the model answers from the results. Add a guard that refuses questions about other employees' data before any AI call happens.

## Functional Requirements

### FR1: Guard refuses other employees' staff IDs
The guard detects staff IDs (like E012 or e012) in the message text. If the message names a staff ID other than the asker's own, the guard returns a refusal. The asker's own ID, or no ID at all, is allowed through.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with "title" and "reason". `guard.refusal_for("Show me E017's claims", "E017")` returns None (the asker's own ID is allowed).

### FR2: Agent loops between model and tools
The agent is a LangGraph StateGraph with three parts:
- **Model step**: calls the AI model with the conversation so far and the available tools; adds the model's reply to the conversation and records the AI call in the steps.
- **Tool step**: calls each tool the model requested; adds the tool results to the conversation and records each tool call in the steps.
- **Routing edge**: if the model asked for tools and fewer than 4 AI calls have been made, loop back to the model step; otherwise end.

**Test:** `agent.answer(session, "What is the status of my last claim?", "E017")` returns a reply mentioning EXP-0033, with steps showing AI call, tool call, AI call (in that order), and ai_calls=2.

### FR3: Agent returns reply, steps, tokens and tool results
The agent returns a dict with:
- `reply`: the model's final text answer (empty string "" if stopped at the limit without one)
- `steps`: the "What I did" lines in the order they happened, made by `ai_step()` and `tool_step()`
- `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`: summed over all AI calls
- `tool_results`: a list of `{"name": tool name, "data": what the tool returned}`

**Test:** The returned dict has all these keys. Tokens add up across multiple AI calls.

## Guardrails

### GR1: No other employees' data reaches the model (enforced in code)
The guard runs before any AI call. A message naming another employee's staff ID is refused immediately with a refusal step. No AI call and no tool call happen for that message.

**How it's enforced:** `handler.py` calls `guard.refusal_for()` first; if it returns a refusal, `handler.handle()` stops and returns the refusal immediately, never calling `agent.answer()`.

**Test:** `handler.handle({"text": "Show me E012's claims", ...}, {"employee_id": "E017", ...})` returns a response with `refusal` set, and its steps show only ["refusal"], no "ai" or "tool".

### GR2: The agent stops after at most 4 AI calls (enforced in code)
A confused model that keeps asking for tools without answering must not loop forever and spend money. The agent's routing edge checks the AI call count; at 4 calls it ends, even if the model asked for more tools.

**How it's enforced:** The state tracks `ai_calls`; the model step increments it; the routing edge compares it to `MAX_AI_CALLS` (which is 4) and ends if the limit is reached.

**Test:** A fake model that asks for tools 100 times is stopped after 4 AI calls, and `result["ai_calls"] == 4`.

## Out of Scope
- Conversation memory across messages (each message is independent)
- Asking the employee clarifying questions mid-conversation
- An allow-list of which employees may see which data
- Filtering tool results after they come back

These features are in the full build the facilitator demonstrates, but are not part of this module.

