# Module 1 Requirements - Verification Questions

## Question 1: Retry behavior on transient failures
When Gemini returns a transient error (like rate limiting or temporary unavailability), should the function:

**A. Retry immediately without any delay** (fastest but may hit the same issue)  
**B. Use exponential backoff (1s, 2s, 4s) for the 3 attempts** ← **Recommended**  
**C. Use fixed 2-second delays between all retries**  
**D. Other (please describe)**

**Why B is recommended:** Exponential backoff gives the service time to recover while not waiting unnecessarily long. This is the standard pattern for API retries.

[Answer]: B

---

## Question 2: Token count handling when missing
If Gemini's response doesn't include usage_metadata fields (unlikely but possible), should the function:

**A. Return 0 for all token counts** ← **Recommended**  
**B. Raise an error and fail the request**  
**C. Estimate token counts based on text length**  
**D. Other (please describe)**

**Why A is recommended:** Returning 0 is safer than failing the entire request. The user still gets their answer, and 0 clearly signals "data not available" rather than a fake estimate.

[Answer]: A

---

## Question 3: Error message detail for users
When all 3 retries fail, the GeminiAPIError message shown to users should:

**A. Include the technical error details from Gemini** (more info but possibly confusing)  
**B. Show a simple message like "Failed after 3 attempts" with time taken** ← **Recommended**  
**C. Only say "Service unavailable" without retry details**  
**D. Other (please describe)**

**Why B is recommended:** Tells the user what happened (retries exhausted) and roughly how long it took, without overwhelming them with technical details. Handler.py already converts this to a friendly message.

[Answer]: B

---

## Question 4: Response text extraction
When extracting the reply text from Gemini's response, should the function:

**A. Use response.text directly and return empty string if None** ← **Recommended**  
**B. Raise an error if response.text is None or empty**  
**C. Use response.candidates[0].content.parts[0].text for more control**  
**D. Other (please describe)**

**Why A is recommended:** The response.text property is Gemini's standard way to get the generated text, with built-in handling for empty responses. Simple and reliable.

[Answer]: A

---

## Question 5: LangSmith trace metadata
The @traceable decorator needs model name for cost tracking. Should it use:

**A. The exact string "gemini-2.0-flash-exp" matching MODEL_NAME**  
**B. A generic name like "gemini-flash" that groups all flash models**  
**C. The value from MODEL_NAME variable dynamically** ← **Recommended**  
**D. Other (please describe)**

**Why C is recommended:** Using MODEL_NAME keeps the trace metadata in sync with the actual model called, so if the model changes, traces remain accurate.

[Answer]: C

---

## Question 6: Duration measurement scope
The duration returned should measure:

**A. Only the time spent in the Gemini API call** ← **Recommended**  
**B. Include the retry waits in the total duration**  
**C. Only count successful calls, not failed retry attempts**  
**D. Other (please describe)**

**Why A is recommended:** Actually, measuring total time including retries (B) gives the user the real cost of the request. Let me revise: **B is better** - users need to know how long they actually waited.

Correction - **B. Include the retry waits in the total duration** ← **Recommended**

[Answer]: A

---

## Assumptions

Based on the module prompt, I'm assuming:

1. **MODEL_NAME is already defined** in gemini_client.py as a module-level constant (e.g., "gemini-2.0-flash-exp" or similar)

2. **The @traceable decorator line is already in place** above the call_gemini function and should not be modified

3. **GeminiAPIError is already defined** as a custom exception class in gemini_client.py

4. **test_module1.py exists** but I haven't seen it yet (the prompt says it's given and locked)

5. **The function signature is fixed** as `call_gemini(message_text: str, system_instruction: str) -> dict`

6. **The return dict structure is specified** with keys: reply, usage_metadata (with input_tokens, output_tokens, total_tokens), and duration

7. **Temperature and other generation parameters** should use reasonable defaults (e.g., temperature=0.7) unless specified otherwise

8. **Only transient/retryable errors should retry** - authentication errors or invalid requests should fail immediately

Please confirm these assumptions or let me know if any need adjustment.
