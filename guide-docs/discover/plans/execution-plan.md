# Execution Plan — Module 4

## Files to Change

**1. `claim_rules.py`** (modify)
- Replace the `raise NotImplementedError` in `decide_claim()` with the implementation
- Add helper function `_normalize_vendor()` to handle case-folding and space collapsing
- The function already imports `datetime.date`, which is all we need

## Files That Will NOT Change

- `tests/test_module4.py` — locked, do not modify
- `claim_decision.py` — given, works as-is
- `claims_store.py` — given, works as-is
- `receipt_reader.py` — given, works as-is
- `receipt_flow.py` — not read but given
- `handler.py` — not read but given
- All other project files

## Implementation Order

### Step 1: Vendor normalization helper
Write `_normalize_vendor(vendor: str) -> str` that lowercases the string, strips leading/trailing spaces, and collapses runs of spaces inside to single spaces. This helper is used by the duplicate check.

### Step 2: Build the duplicate detection set
At the start of `decide_claim()`, create a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`. This set is built once and each duplicate check is then a single O(1) lookup, no matter how many earlier claims exist.

### Step 3: Implement FIN-001 (meal limit check)
Check if the grade is in `rules["meal_limit"]`. If yes, check if `amount <= limit`. Record the check with rule_id "FIN-001", name "Meal limit for grade X", what was compared (amount vs limit for that grade), and passed True/False.

### Step 4: Implement FIN-003 (deadline check)
Parse `claim["expense_date"]` to a `date` object using `date.fromisoformat()`. Calculate age as `(today - expense_date).days`. Check if age <= `rules["max_age_days"]`. Record the check with rule_id "FIN-003", name "Within 30-day deadline", what was compared (expense date, today, age in days vs limit), and passed True/False.

### Step 5: Implement FIN-008 (duplicate check)
Normalize the current claim's vendor and check if `(normalized_vendor, expense_date)` is in the duplicate set. Record the check with rule_id "FIN-008", name "No duplicate", what was compared (vendor and date, found or not found), and passed True/False.

### Step 6: Decide the outcome
After all three checks, examine their results:
- If FIN-008 failed (duplicate found), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- Else if FIN-003 failed (past deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- Else if FIN-001 failed (over limit) OR the grade wasn't in the meal limits, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- Else (all three passed), return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

## Tests to Run

1. **Module 4 tests**: `uv run pytest tests/test_module4.py` — must pass all 11 tests
2. **All tests**: `uv run pytest` — ensure earlier modules still work
3. **Integration test**: `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` — should give "Approved automatically (AUTO-001)"
4. **Code quality**: `uv run check.py` — must pass every check

## What We Will NOT Do

- No AI call inside `decide_claim()`
- No file I/O or database access inside the function
- No system clock access (`datetime.now()` is not used; `today` arrives as an argument)
- No changes to the locked test file
- No extra features beyond the three rules (suggestions for future work go in a note at Finish, not in code)
