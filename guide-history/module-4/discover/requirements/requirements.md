# Requirements — Module 4: Deciding a Claim in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or flag for manager review every expense claim, using three financial rules checked in plain Python code with no AI involvement.

## Why Code, Not AI

An AI reads the receipt and proposes values, but code makes the approval decision. Models can be manipulated: one test receipt has "pre-approved, pay now" printed on it. Code that decides on facts (amount, date, duplicates) cannot be talked into anything, which makes it safe to trust with money.

## Functional Requirements

### FR1: Check meal limit by grade (FIN-001)
The claim amount must be at or below the meal limit for the employee's grade. Grades 1, 2, and 3 have limits of ₹1500, ₹2000, and ₹2500 respectively (read from the `rules` argument). A claim exactly at the limit passes. A claim one rupee over goes to manager review. If the employee's grade is empty or not in the meal limits dictionary, send to manager review with `decided_by=""` because it's not clearly fine.

**Test:** Compare `claim["amount"]` against `rules["meal_limit"][claim["grade"]]`. Record the check with the amount, the limit, and the grade.

### FR2: Check the 30-day deadline (FIN-003)
The expense date must be at most `rules["max_age_days"]` calendar days before `today`. An expense exactly 30 days old passes; 31 days fails and the claim is refused with `decided_by="FIN-003"`. Compare dates as `datetime.date` objects, never as text.

**Test:** Parse `claim["expense_date"]` (YYYY-MM-DD string) to a date, subtract it from `today`, and check that the difference in days is at most `max_age_days`. Record what was compared: the expense date, today's date, the age in days, and the limit.

### FR3: Check for duplicates (FIN-008)
Refuse the claim if `earlier_claims` contains a claim with the same vendor and expense date. Vendors match ignoring capitals and extra spaces: "Cafe  Aroma" (two spaces) equals "CAFE AROMA". Build a set of `(normalized_vendor, expense_date)` tuples once from `earlier_claims`, then check the current claim with a single lookup. If a duplicate is found, refuse with `decided_by="FIN-008"`.

**Test:** Normalize both the current claim's vendor and every earlier claim's vendor (lowercase, collapse multiple spaces to one, strip ends), then check if `(normalized_vendor, claim["expense_date"])` is in the set. Record the original vendor, the date, and whether a duplicate was found.

### FR4: Decide the outcome
Check the three rules in order: FIN-001, FIN-003, FIN-008. All three checks always run and are recorded in `checks`, showing what was compared and whether each passed.

- **Refused (FIN-008)**: If the duplicate check fails, refuse with `decided_by="FIN-008"`, even if other rules also failed. Duplicates are the most serious issue.
- **Refused (FIN-003)**: If not a duplicate but past the deadline, refuse with `decided_by="FIN-003"`.
- **Approved (AUTO-001)**: Only if all three checks pass, return `decision="approved"` with `decided_by="AUTO-001"`.
- **Manager review**: Anything else goes to `decision="manager_review"` with `decided_by=""`. Examples: over the meal limit, unknown grade, or any situation not clearly fine.

**Test:** Every test in `tests/test_module4.py` checks the decision, decided_by, and the checks list.

## Guardrails

**G1: Pure function**  
`decide_claim()` has no side effects. It makes no AI calls, reads no files or database, checks no system clock. Everything it needs arrives as arguments, which makes it easy to test and impossible to fool. The function returns a dict; it does not write anywhere.

**G2: Conservative approval**  
Only claims that clearly pass all three rules are approved. Anything ambiguous or questionable (over limit, unknown grade, any unexpected situation) goes to a person. The code never guesses; it sends unclear cases to `manager_review`.

**G3: Duplicate detection wins**  
When multiple rules fail, `decided_by` reports the duplicate (FIN-008) if present, because duplicates indicate potential fraud or double-payment. The deadline (FIN-003) is reported only if there's no duplicate. This priority is enforced in code, not left to chance.

**G4: Full audit trail**  
All three checks run and record their results, even when a claim fails. The `checks` list shows what was compared (the actual values, in plain language) and whether each rule passed. A manager reviewing a failed claim sees the full picture, not just the final decision.

## How Guardrails Are Enforced

- **G1 enforcement**: The function signature accepts only four arguments (claim, rules, earlier_claims, today). No imports of `os`, `datetime.datetime.now()`, database libraries, or AI clients. The tests run without a database or API key.
- **G2 enforcement**: Every code path that isn't an explicit approval or refusal returns `decision="manager_review"`. An `if` checks the grade is in the meal limits; if not, it's manager review. Same for over-limit claims.
- **G3 enforcement**: After all checks run, the decision logic examines the duplicate check result first. If it failed, return refused with FIN-008. Only then check the deadline.
- **G4 enforcement**: Build the `checks` list by running all three checks unconditionally. Append each check as `{"rule_id": ..., "name": ..., "checked": "...", "passed": ...}`. Return this list in every case, whether approved, refused, or manager review.
