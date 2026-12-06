# Module 1 Execution Plan

## Files to Change

### 1. `gemini_client.py` - Implement call_gemini() function body
**What changes:**
- The function body of `call_gemini(message_text, system_instruction)`
- Currently has an existing implementation that I'll review and potentially rewrite to match requirements exactly

**What stays:**
- Module imports (google.genai, tenacity, langsmith, etc.)
- MODEL_NAME constant
- GeminiAPIError class definition
- The @traceable decorator line above call_gemini()
- Logging configuration

**Implementation approach:**
1. Get GEMINI_API_KEY from environment (raise ValueError if missing)
2. Create genai.Client with the API key
3. Record start time for duration measurement
4. Use tenacity retry decorator on a helper function for the actual API call
5. Call client.models.generate_content() with MODEL_NAME, message_text, and GenerateContentConfig
6. Extract reply text from response.text (empty string if None)
7. Extract token counts from response.usage_metadata (0 if fields missing)
8. Calculate duration (end time - start time)
9. Return structured dict with reply, usage_metadata, and duration
10. Catch RetryError when all attempts fail and raise GeminiAPIError with appropriate message

## Tests to Write

### Create `tests/test_module1.py` (if it doesn't exist as "given")
The prompt says this file is "given and locked", but it doesn't exist. I'll check if I should:
- **Option A:** Create the test file based on the requirements
- **Option B:** Ask the student for the test file

Since the prompt says tests are locked and given, I'll note this as a question for the student.

**If I need to create tests, they will cover:**
1. Successful API call returns dict with reply, usage_metadata, and duration
2. Token counts are extracted correctly from response.usage_metadata
3. Missing token fields default to 0
4. Reply text extraction handles None/missing text
5. Retry logic attempts up to 3 times with exponential backoff
6. GeminiAPIError is raised after 3 failed attempts
7. No API key appears in error messages or logs

## Integration Testing

After implementation, test with:

1. **Unit tests:** `uv run pytest tests/test_module1.py`
   - Should pass all tests (live test skipped)
   
2. **Real API call:** `uv run ask.py "What is FinnacleDesk?" --as E012`
   - Should return a reply
   - Should show real token counts (input_tokens, output_tokens, total_tokens all > 0)
   - Should complete without errors

3. **Full system check:** `uv run check.py`
   - All 8 checks should pass

## What I Will NOT Do

- ❌ Modify the @traceable decorator or its parameters
- ❌ Change imports or library versions in pyproject.toml
- ❌ Modify handler.py, main.py, ask.py, check.py, or ui/ files
- ❌ Add logging of the API key
- ❌ Estimate or calculate token counts (only read from response)
- ❌ Add extra features beyond the requirements (e.g., caching, rate limiting)

## Questions Before Implementation

**Q: Does tests/test_module1.py exist?**
The prompt says it's "given and locked", but I don't see it in the tests/ directory. Should I:
- Create it based on requirements?
- Wait for you to provide it?
- Proceed with implementation and run ask.py + check.py for validation?

## Summary

This is a **single-file change** to implement one function (`call_gemini` body in `gemini_client.py`). The existing implementation will be reviewed and adjusted to exactly match the approved requirements, particularly:
- Exponential backoff retry (1s, 2s, 4s, max 3 attempts)
- Return 0 for missing token counts
- Duration measures only the API call time (not retry waits per Q6 answer)
- Use MODEL_NAME dynamically
- Simple error message after retries exhausted
