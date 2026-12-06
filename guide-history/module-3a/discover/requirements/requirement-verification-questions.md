# Module 3a: Requirement Verification Questions

## Questions

### Q1: Error handling for missing asker
When a call arrives with no asker_id in the request's _meta, what should the error message say?

**A.** "Missing asker_id in request metadata"
**B.** "Authentication required" ← **Recommended**: clearer for the agent and aligns with security patterns
**C.** "No asker provided"
**D.** Other (please describe)

**Why B:** It signals a security boundary clearly and matches what the test checks for ("asker" in the error message).

[Answer]: b

---

### Q2: Empty result when employee has no claims
When an employee exists but has submitted no claims, should the tool return an empty list or raise an error?

**A.** Return an empty list `[]` ← **Recommended**: simplest for the agent, it can say "you have no claims"
**B.** Raise an error "No claims found for this employee"
**C.** Return `{"claims": [], "message": "No claims found"}`
**D.** Other (please describe)

**Why A:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. Consistent behavior for both "no employee" and "no claims" cases.

[Answer]: a

---

### Q3: Date format in expense_date and submitted_on
The CSV has dates like "2026-12-07". Should the tool return them as strings in YYYY-MM-DD format, or convert them to a different format?

**A.** Keep as YYYY-MM-DD strings ← **Recommended**: matches the success criteria and is easy for the model to read
**B.** Convert to ISO 8601 with time (2026-12-07T00:00:00Z)
**C.** Convert to epoch timestamps
**D.** Other (please describe)

**Why A:** The success criteria say "dates as YYYY-MM-DD", and the test checks `claim["expense_date"] == "2026-12-07"`.

[Answer]: a

---

### Q4: Amount field format
The CSV has amounts like "650" and "4200". Should these be returned as integers, floats, or strings?

**A.** Return as integers (650, 4200) ← **Recommended**: matches CSV data type and is clear for rupees
**B.** Return as floats (650.0, 4200.0)
**C.** Return as strings with currency ("₹650", "₹4,200")
**D.** Other (please describe)

**Why A:** The CSV values are integers, and the tool description will say "amounts in rupees" so the agent knows the unit.

[Answer]: a

---

### Q5: Status field values
The CSV has status values like "approved" and "pending". Should we document all possible status values, or leave that flexible?

**A.** Document only the values seen in the data (approved, pending) ← **Recommended**: accurate to the current data
**B.** State "status is a string with values like 'approved' or 'pending'"
**C.** Don't document status values, just say "approval status"
**D.** Other (please describe)

**Why B:** More flexible if new statuses are added later, and the model only needs to know it's about approval.

[Answer]: b

---

### Q6: Field inclusion in the response
Should the tool return all eight CSV columns, or only a subset?

**A.** Return all eight columns from the CSV ← **Recommended**: the test checks all eight fields
**B.** Omit decided_by (it's auto-approval or empty)
**C.** Add computed fields like "age_in_days" for submitted_on
**D.** Other (please describe)

**Why A:** The test `test_each_claim_has_the_described_fields` checks for all eight: claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on.

[Answer]: a

---

## Assumptions

I am making these assumptions based on the files I read:

1. **CSV structure is stable**: The expense_claims.csv column order and names won't change during this module.

2. **Employee IDs in the CSV match employees.csv**: Every employee_id in expense_claims.csv refers to a real employee, though an employee may have zero claims.

3. **No data validation beyond asker_id**: The tool won't check if the asker_id matches a valid employee in employees.csv; it simply returns whatever claims match that ID (possibly an empty list).

4. **Newest first means by expense_date**: "Newest first" refers to sorting by expense_date descending, not submitted_on. (E012's claims are EXP-0031 with expense_date 2026-12-02, then EXP-0027 with expense_date 2026-11-20.)

5. **The CSV file path is relative to the project root**: The tool will read `data/expense_claims.csv` using a path relative to the project folder, the same way handbook_search likely reads the handbook.

6. **Standard error logging uses Python's logging module**: Following the existing pattern in server.py with `logger.info()`, which outputs to stderr by default.

Please review these assumptions and let me know if any need adjustment.
