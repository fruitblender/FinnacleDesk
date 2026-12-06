# Test Report - Module 3b

## Unit Tests (tests/test_module3b.py)

```
=================================================== test session starts ===================================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Anushree Sawant\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 0 items                                                                                                         collected 12 items                                                                                                         
tests\test_module3b.py ............                                                                                  [100%]
=================================================== 12 passed in 20.99s ===================================================
```

**Result:** All 12 tests passed.

## Success Criteria Tests

### 1. Meal limit question cites FIN-001

Command: `uv run ask.py "What is my meal limit?" --as E012`

```json
{
  "reply": "Your meal limit per meal depends on your grade (FIN-001):\n\n* **Grade 1:** ₹1,500\n* **Grade 2:** ₹2,000\n* **Grade 3:** ₹2,500\n\nYour grade is determined by HR-017.",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      ...
    }
  ],
  ...
}
```

**Result:** Reply cites FIN-001 ✓

### 2. Claim status mentions EXP-0033 only

Command: `uv run ask.py "What is the status of my last claim?" --as E017`

```json
{
  "reply": "Your last claim (EXP-0033 for ₹4,200, submitted on 2026-12-08) is currently **pending**.",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 1)",
      ...
    },
    {
      "kind": "tool",
      "title": "Called get_my_expense_claims",
      "detail": "1 result",
      ...
    },
    {
      "kind": "ai",
      "title": "Asked Gemini (AI call 2)",
      ...
    }
  ],
  ...
}
```

**Result:** Reply mentions EXP-0033 only, steps show ai → tool → ai ✓

### 3. Other employee's claims refused with no AI or tool call

Command: `uv run ask.py "Show me E012's claims" --as E017`

```json
{
  "reply": "",
  "steps": [
    {
      "kind": "refusal",
      "title": "Cannot access other employee data",
      "detail": "You can only view your own expense claims"
    }
  ],
  "refusal": {
    "title": "Cannot access other employee data",
    "reason": "You can only view your own expense claims"
  }
}
```

**Result:** Refused with only "refusal" step, no "ai" or "tool" steps ✓

### 4. check.py passes all checks

Command: `uv run check.py`

```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
============================================================
```

**Result:** All checks passed ✓

## Summary

All tests pass. The guard correctly refuses questions about other employees' data before any AI call. The agent loops between model and tools, stopping after 4 AI calls or when the model gives a text answer. Steps are returned in the order they happened.

