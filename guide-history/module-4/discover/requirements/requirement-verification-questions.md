# Requirements Verification Questions — Module 4

## Question 1: Order of rule checking
When a claim fails multiple rules (for example, it's both over the limit AND a duplicate), which failure should be reported in `decided_by`?

**Options:**
A. First failure encountered when checking FIN-001, FIN-003, FIN-008 in that order
B. FIN-008 (duplicate) always wins if present, regardless of other failures ✓ (Recommended)
C. FIN-003 (deadline) takes priority over FIN-008
D. Other (please describe)

**Why B:** The test `test_a_duplicate_wins_over_the_deadline` explicitly checks this. Duplicates are the most serious issue (potential fraud or double-payment), so they should be reported even when the claim is also late.

[Answer]: b

---

## Question 2: Unknown grade handling
When an employee's grade is empty or not in the meal_limit dictionary, what should happen?

**Options:**
A. Use a default limit (for example, the lowest grade's limit)
B. Refuse the claim automatically
C. Send to manager_review with decided_by="" ✓ (Recommended)
D. Other (please describe)

**Why C:** The rule is "anything not clearly fine goes to manager_review, never to approval". An unknown grade isn't clearly fine, and it's not a rule violation worth refusing—a person should look at it.

[Answer]: c

---

## Question 3: Vendor normalization for duplicates
The rule says vendors match "ignoring capitals and extra spaces". Should this normalization also collapse multiple spaces inside the name, or only trim ends?

**Options:**
A. Trim leading/trailing spaces only
B. Trim ends AND collapse runs of spaces inside to single spaces ✓ (Recommended)
C. Remove all spaces completely
D. Other (please describe)

**Why B:** "Cafe  Aroma" (two spaces) should match "CAFE AROMA" per the test. This requires both case-folding and collapsing internal space runs. The pattern matches how `claims_store.normalise_vendor()` works.

[Answer]: b

---

## Question 4: Date comparison boundary
The rule says "at most max_age_days old". If today is 2026-12-09 and max_age_days is 30, does an expense dated 2026-11-09 pass or fail?

**Options:**
A. Pass (exactly 30 days old is within the limit) ✓ (Recommended)
B. Fail (must be strictly less than 30 days)
C. Other (please describe)

**Why A:** The test `test_thirty_days_old_passes` confirms this. "At most 30 days" includes day 30 itself. The 31st day is the first to fail.

[Answer]: a

---

## Question 5: Check recording when multiple rules fail
If a claim is over the limit AND past the deadline, should both checks be recorded in the `checks` list, or only up to the first failure?

**Options:**
A. All three checks always, showing which passed and which failed ✓ (Recommended)
B. Stop at the first failure and record only checks up to that point
C. Record only the failing check
D. Other (please describe)

**Why A:** The test `test_each_check_says_what_was_compared` examines all checks even for a failed claim. The full audit trail helps the manager understand what went wrong. All three checks run in order, each recording its result.

[Answer]: a

---

## Question 6: What goes in the "checked" field
Each check must have a `"checked"` field describing what was compared. How detailed should this be?

**Options:**
A. Just the rule name (for example "Meal limit")
B. The values compared, in plain language (for example "₹2600 against limit ₹2500 for grade 3") ✓ (Recommended)
C. A code reference (for example "claim.amount <= rules['meal_limit'][grade]")
D. Other (please describe)

**Why B:** The test `test_each_check_says_what_was_compared` checks that `check["checked"]` exists and is not empty. A human-readable description of what was compared makes the audit trail useful. It should show the actual values, not just the rule name.

[Answer]: b

---

## Assumptions

1. **Date format in claim**: The `expense_date` field arrives as a string in YYYY-MM-DD format and must be parsed to `datetime.date` for comparison with `today`.

2. **Amount is numeric**: The `amount` field in the claim is already a number (int or float), not a string.

3. **Earlier claims structure**: Each dict in `earlier_claims` has at least `vendor` (string) and `expense_date` (string in YYYY-MM-DD format).

4. **Rules dictionary shape**: `rules["meal_limit"]` is a dict mapping grade strings to float amounts, and `rules["max_age_days"]` is an int.

5. **Return value completeness**: Every return must include `decision`, `decided_by`, and `checks` (a list of dicts with `rule_id`, `name`, `checked`, and `passed`).

6. **Check order matters**: The three checks appear in `checks` in the order FIN-001, FIN-003, FIN-008, as this is the order they're checked.
