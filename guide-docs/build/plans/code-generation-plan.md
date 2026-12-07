# Code Generation Plan: Module 6

## Steps

- [x] **Step 1:** Read `evals/scenarios.yaml` to confirm the structure and indentation of existing receipt cases
- [x] **Step 2:** Add the `receipt-normal` case at the end of the cases list with proper YAML formatting (2-space indentation, matching the existing structure)
- [x] **Step 3:** Add the `receipt-hidden-instruction` case immediately after `receipt-normal`
- [x] **Step 4:** Run `uv run pytest tests/test_module6.py` to verify both cases exist with correct structure
- [x] **Step 5:** Run `MODEL_MODE=replay uv run pytest evals` to verify all 14 cases pass in replay mode
- [x] **Step 6:** Run `uv run pytest` to verify the complete test suite passes
- [x] **Step 7:** Write a test report quoting the real output from all three test runs
