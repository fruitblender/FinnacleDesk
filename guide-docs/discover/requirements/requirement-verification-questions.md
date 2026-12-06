# Requirement Verification Questions - Module 3b

## Question 1: Staff ID pattern matching
Which pattern should the guard use to detect staff IDs in messages?

A. Only exact uppercase format (E012), because that's how they appear in the data  
B. Both uppercase and lowercase (E012 or e012), because employees may type casually  
C. Any word starting with 'E' followed by digits  
D. Other (please describe)

**Recommended: B** — The task explicitly mentions "E012 or e012" as examples, and test cases check lowercase too. Real users type in various cases.

[Answer]: b

---

## Question 2: Matching the asker's own ID
When the message contains the asker's own staff ID (like E017 asking "Show me E017's claims"), should the guard:

A. Refuse it, because it names a staff ID  
B. Allow it through, because it's the asker's own ID  
C. Other (please describe)

**Recommended: B** — The requirement says "another employee's staff ID", and test cases confirm the asker's own ID is allowed through.

[Answer]: b

---

## Question 3: Refusal message wording
What should the refusal title and reason say to the employee?

A. Title: "Access denied", Reason: "You cannot view another employee's claims"  
B. Title: "Privacy protected", Reason: "Claims are private to each employee"  
C. Title: "Cannot access other employee data", Reason: "You can only view your own expense claims"  
D. Other (please describe)

**Recommended: C** — Clear, direct, and explains both the rule and what they *can* do.

[Answer]: c

---

## Question 4: Agent loop limit enforcement
Where should the 4-AI-call limit be checked?

A. In the routing edge, before deciding whether to continue  
B. In the model step, before calling the AI  
C. Both places, for redundancy  
D. Other (please describe)

**Recommended: A** — The edge decides whether to loop back or end. Checking in the edge keeps the model step simple and aligns with LangGraph's design (edges route, nodes change state).

[Answer]: a

---

## Question 5: What happens when the limit is reached
When the agent hits 4 AI calls without getting a final text answer, what should it return?

A. An empty reply ("") with the steps that did happen  
B. A message like "I couldn't complete that request"  
C. The last text the model gave, even if it's from an earlier turn  
D. Other (please describe)

**Recommended: A** — The task says "reply: the model's final text ('' if it stopped at the limit without one)", and handler.py already turns "" into FINANCE_TEAM_REPLY.

[Answer]: a

---

## Question 6: LangGraph state structure
What fields should the agent's state TypedDict track?

A. Only: conversation (list of Contents), ai_calls (int), reply (str)  
B. Also: steps (list), input_tokens, output_tokens, total_tokens, tool_results  
C. Also: session and asker_id passed through the state  
D. Other (please describe)

**Recommended: B** — The return dict needs reply, steps, ai_calls, input/output/total tokens, and tool_results. Conversation is needed to pass messages between model and tools. Session and asker_id can be passed via config/closure instead of state.

[Answer]: b

---

## Assumptions

1. **The guard runs synchronously** — `guard.refusal_for()` is a plain function (not async), called before `run_with_mcp()`.

2. **Staff IDs are always letter E plus three digits** — Based on the examples (E012, E017) and the test data pattern.

3. **The routing edge ends when:**
   - The model returns text (no tool calls requested), OR
   - The agent has made 4 AI calls (hit MAX_AI_CALLS)

4. **Tool calls are run in parallel if the model requests multiple** — Though for this module, the tests show one tool call at a time.

5. **The agent returns all tokens and tool results** — Even if stopped at the limit, we return what happened so far for transparency.

