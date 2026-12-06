# Module 4 Audit Trail

## Start, 2026-12-06T15:42:05Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the project files and created guide-docs structure
**Decision:** Starting Module 4 workflow, ready to move to Requirements stage

## Requirements preparation, 2026-12-06T15:43:10Z
**Student said:** "ok"
**Done:** Moving to Requirements stage, preparing verification questions
**Decision:** Proceeding with requirements questions

## Requirements answers received, 2026-12-06T15:44:27Z
**Student said:** "i answered the questions. please proceed"
**Done:** Received answers (all matched recommendations: B, C, B, A, A, B)
**Decision:** Writing requirements document

## Requirements approval, 2026-12-06T15:45:33Z
**Student said:** "approved and prceed"
**Done:** Requirements document approved, moving to Execution Plan
**Decision:** Writing execution plan

## Execution Plan approval, 2026-12-06T15:49:11Z
**Student said:** "approved and proceed"
**Done:** Execution plan approved, moving to Code Generation Plan
**Decision:** Writing code generation plan

## Code Generation Plan approval, 2026-12-06T15:54:21Z
**Student said:** "approved and proceed"
**Done:** Code generation plan approved, moving to Code and Test Run
**Decision:** Implementing decide_claim() and running tests

## Code and Test Run approval, 2026-12-06T15:58:43Z
**Student said:** "approves and proceed"
**Done:** Implementation complete, all tests pass, moving to Finish
**Decision:** Writing Finish entry in audit.md and updating guide-state.md

## Finish, 2026-12-06T15:58:56Z
**Done:** Module 4 complete

### Deliverable
- `claim_rules.py`: Implemented `decide_claim()` with three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) in pure Python

### Implementation Summary
Added `_normalize_vendor()` helper and implemented the three-rule decision logic:
1. FIN-001 checks amount against grade's meal limit (unknown grades → manager review)
2. FIN-003 checks expense age in days (≤30 passes, 31+ fails)
3. FIN-008 checks for duplicates using a set of normalized (vendor, date) pairs

All three checks always run and record results. Decision priority: duplicate > deadline > manager review > approved. Only claims passing all three rules are approved; anything unclear goes to a person.

### Test Results
- `uv run pytest tests/test_module4.py`: **11 passed in 0.08s**
- `uv run pytest`: **43 passed in 60.73s (0:01:00)** (all earlier modules still work)
- RC-14 integration test: **"Approved automatically (AUTO-001). Claim EXP-0034 is filed: UDUPI CORNER, 2026-12-08, ₹1,800."**
- `uv run check.py`: **Results: 8/8 checks passed. ✓ All checks passed!**

### Why This Is Safe
The function is pure: no AI calls, no file I/O, no database access, no system clock. Everything arrives as arguments. Code that decides on facts (amount, date, duplicates) cannot be manipulated, which makes it safe to trust with money. Conservative approval ensures only clearly valid claims are auto-approved.

### Suggestion for Future Work
Consider adding a rule for receipts with rounded totals (all zeros, like ₹2,000.00) which sometimes indicate estimated or missing receipts, flagging them for review.
