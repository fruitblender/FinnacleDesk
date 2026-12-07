# Module 5: Execution Plan

## Files to change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:

1. **`sign(payload, key)`** - Create HMAC-SHA256 signature
   - Import `hmac` and `hashlib` at the top of the file
   - Encode the payload string to UTF-8 bytes
   - Use `hmac.new(key, payload_bytes, hashlib.sha256)` to create the HMAC
   - Return the digest as lowercase hexadecimal (`.hexdigest()`)

2. **`make_token(claim_id, decision, expires_at, key)`** - Build a signed token
   - Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
   - Call `sign()` on this payload with the key
   - Return the payload with the signature appended: `f"{payload}.{signature}"`

3. **`check_token(token, key, now)`** - Validate token format, signature, and expiry
   - Split the token by dots; expect exactly 4 parts
   - Validate each part using regex patterns:
     - Claim ID matches `^EXP-\d+$`
     - Decision is "approve" or "reject"
     - Expiry matches `^\d{1,12}$` (1-12 digits)
     - Signature matches `^[0-9a-f]{64}$` (64 hex chars)
   - If validation fails, return `("invalid", "", "")`
   - Recompute the signature of the first three parts
   - Compare using `hmac.compare_digest(computed_signature, provided_signature)`
   - If signatures don't match, return `("invalid", "", "")`
   - Check if `now >= int(expiry)`; if so, return `("expired", claim_id, decision)`
   - Otherwise return `("ok", claim_id, decision)`

4. **`record_decision(conn, claim_id, new_status)`** - Execute guarded UPDATE
   - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
   - Use parameters: `(new_status, claim_id)`
   - Get the cursor's `rowcount` to see how many rows changed
   - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided)
   - Do not commit

## Tests to run

1. **`uv run pytest tests/test_module5.py`** - The locked tests for this module
2. **`uv run pytest`** - All tests including earlier modules
3. **`uv run approvals.py list`** - Show waiting claims with approval links
4. **`uv run approvals.py decide "<link>"`** - Test deciding a claim from the terminal
5. **`uv run check.py`** - Project-wide checks

## What I will not do

- I will not change any files other than `links.py`
- I will not modify the locked test file `tests/test_module5.py`
- I will not modify `approvals.py`, `approval_pages.py`, or any other given files
- I will not add logging or printing of the secret key
- I will not test through the web UI during code generation (that's for the student's manual checks)
- I will not add extra features beyond the four required functions
