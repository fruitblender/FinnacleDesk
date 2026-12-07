# Code Generation Plan — Module 4

## Implementation Steps

### Step 1: Add vendor normalization helper
- [x] Write `_normalize_vendor(vendor: str) -> str` function above `decide_claim()`
- [x] Use `vendor.strip()` to remove leading/trailing spaces
- [x] Use `.lower()` to convert to lowercase
- [x] Use `re.sub(r"\s+", " ", ...)` to collapse multiple spaces to single spaces
- [x] Import `re` at the top of the file

### Step 2: Set up the function structure
- [x] Remove the `raise NotImplementedError` line
- [x] Initialize empty `checks = []` list to collect the three check results
- [x] Parse `claim["expense_date"]` to a date object: `expense_date = date.fromisoformat(claim["expense_date"])`
- [x] Build duplicate set: `earlier_set = {(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`

### Step 3: Implement FIN-001 meal limit check
- [x] Get the grade: `grade = claim["grade"]`
- [x] Get meal limits dict: `meal_limits = rules["meal_limit"]`
- [x] Check if grade is in meal_limits
- [x] If grade exists, get the limit and check `claim["amount"] <= limit`
- [x] Build the "checked" string showing the amount, limit, and grade
- [x] Append check dict to `checks`: `{"rule_id": "FIN-001", "name": "Meal limit for grade X", "checked": "...", "passed": True/False}`
- [x] Store the pass/fail result for later decision logic

### Step 4: Implement FIN-003 deadline check
- [x] Calculate age in days: `age_days = (today - expense_date).days`
- [x] Get max age: `max_age_days = rules["max_age_days"]`
- [x] Check if `age_days <= max_age_days`
- [x] Build the "checked" string showing expense date, today, age in days, and the limit
- [x] Append check dict to `checks`: `{"rule_id": "FIN-003", "name": "Within 30-day deadline", "checked": "...", "passed": True/False}`
- [x] Store the pass/fail result for later decision logic

### Step 5: Implement FIN-008 duplicate check
- [x] Normalize the current claim's vendor: `normalized_vendor = _normalize_vendor(claim["vendor"])`
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in `earlier_set`
- [x] A match means it's a duplicate, so the check fails
- [x] Build the "checked" string showing the vendor, date, and whether a duplicate was found
- [x] Append check dict to `checks`: `{"rule_id": "FIN-008", "name": "No duplicate", "checked": "...", "passed": True/False}`
- [x] Store the pass/fail result for later decision logic

### Step 6: Decide the outcome based on check results
- [x] Check if duplicate check failed (FIN-008): if so, return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Check if deadline check failed (FIN-003): if so, return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Check if meal limit check failed OR grade wasn't in limits: if so, return `{"decision": "manager_review", "decided_by": "", "checks": checks}`
- [x] If all three passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`

### Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module4.py` and confirm all 11 tests pass
- [x] Run `uv run pytest` and confirm all earlier module tests still pass
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012` and confirm "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` and confirm all checks pass

## Implementation Notes

- **Vendor normalization**: Use regex `\s+` to match one or more whitespace characters and replace with a single space. This handles tabs, newlines, and multiple spaces.
- **Date parsing**: `date.fromisoformat()` accepts YYYY-MM-DD strings directly, no need for strptime.
- **Check order matters**: The checks list must have FIN-001, FIN-003, FIN-008 in that order, as tests verify this.
- **Decision priority**: Duplicate (FIN-008) wins over deadline (FIN-003) when both fail, per the test `test_a_duplicate_wins_over_the_deadline`.
- **Conservative approval**: Unknown grade or over-limit both go to manager_review, never to approval.
