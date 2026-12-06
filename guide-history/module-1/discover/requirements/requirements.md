# Module 1 Requirements: Gemini API Client

## Goal
Implement the `call_gemini()` function that reliably calls Google's Gemini AI model, handles temporary failures with retries, and reports accurate token usage for cost tracking in LangSmith.

## Functional Requirements

### FR1: Call Gemini API with proper configuration
The function must call Gemini using:
- Client initialization: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Model: The MODEL_NAME constant defined in the module
- API call: `client.models.generate_content()` with message text, system instruction, and configuration
- **Test:** Mock Gemini client responds with generated text

### FR2: Extract and return the AI's reply text
The function must extract the reply from `response.text`, returning an empty string if the response has no text.
- **Test:** Function returns the text from response.text; returns "" for None/missing text

### FR3: Extract and return accurate token counts
The function must read token usage from `response.usage_metadata` and return three counts:
- `input_tokens` from `prompt_token_count`
- `output_tokens` from `candidates_token_count`  
- `total_tokens` from `total_token_count`
- If any field is missing, return 0 for that field (don't fail the request)
- **Test:** Function returns actual token counts from metadata; returns 0 for missing fields

### FR4: Measure and return call duration
The function must measure the time from just before the API call to just after it completes (not including retry waits), and return duration in seconds.
- **Test:** Duration is measured in seconds and reflects only the successful API call time

### FR5: Retry on transient failures with exponential backoff
The function must retry failed API calls up to 3 attempts total, using exponential backoff:
- Wait times: 1 second, 2 seconds, 4 seconds (tenacity: `wait_exponential(multiplier=1, min=1, max=4)`)
- Maximum attempts: 3 (tenacity: `stop_after_attempt(3)`)
- **Test:** Function retries twice (up to 3 total attempts) before failing; waits increase exponentially

### FR6: Raise GeminiAPIError when all retries fail
After exhausting all 3 retry attempts, the function must raise a `GeminiAPIError` with a message indicating failure and approximate total time taken.
- Message format: "Failed to get response from Gemini after 3 attempts (took Xs)"
- **Test:** After 3 failed attempts, GeminiAPIError is raised with failure message

### FR7: Return structured response dictionary
The function must return a dict with exactly these keys:
```python
{
    "reply": str,              # The AI's response text
    "usage_metadata": {
        "input_tokens": int,   # Prompt tokens
        "output_tokens": int,  # Response tokens
        "total_tokens": int    # Sum of input + output
    },
    "duration": float          # Seconds taken for the call
}
```
- **Test:** Returned dict has all required keys with correct types

## Guardrails

### G1: API key must never be logged or exposed
The GEMINI_API_KEY from .env must never appear in:
- Log messages
- Error messages  
- Return values
- Any file written by the function
- **Enforcement:** Code only reads the key from environment and passes it to the client; never prints, logs, or stores it
- **Test:** Check that no log output or error message contains the actual API key string

### G2: Never estimate or invent token counts
Token counts must come directly from Gemini's `usage_metadata`. If unavailable, return 0, not an estimate.
- **Enforcement:** Code only reads from `response.usage_metadata` fields; uses 0 as fallback
- **Test:** When metadata is missing, function returns 0, not calculated estimates

### G3: Preserve LangSmith tracing configuration
The existing `@traceable` decorator line must not be modified. The function body is implemented below it.
- **Enforcement:** Only the function body changes; decorator remains untouched
- **Test:** Visual inspection that @traceable line is unchanged from given version

## How Each Requirement Will Be Tested

**Unit tests** (`tests/test_module1.py` - locked, uses mocked Gemini):
- Mock Gemini responses to verify correct extraction of text and tokens
- Simulate failures to verify retry logic and exponential backoff
- Verify error handling raises GeminiAPIError after retries exhausted
- Verify 0 returned when token metadata is missing

**Integration test** (via `uv run ask.py` with real API):
- Verify real Gemini call succeeds with actual API key from .env
- Verify returned token counts are positive integers from real usage
- Verify reply text is non-empty and coherent

**Setup validation** (`uv run check.py`):
- Verify handler.handle() successfully uses call_gemini()
- Verify POST /api/chat endpoint works end-to-end
- Verify Gemini API responds to test question
- Verify no API keys in logs or output

## Success Criteria Summary

The module is complete when:
1. ✅ `uv run pytest tests/test_module1.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. ✅ `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with real token counts > 0
3. ✅ `uv run check.py` - all 8 checks pass
