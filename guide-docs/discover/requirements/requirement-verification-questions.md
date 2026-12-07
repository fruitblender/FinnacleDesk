# Module 5: Requirements Verification Questions

## Questions

No questions need answers for this module. The contract is completely defined by the docstrings in `links.py`, the locked tests in `tests/test_module5.py`, and the rules in the module prompt.

## Assumptions

I am making these assumptions based on the given files and rules:

1. **Token format is fixed:** `claim_id.decision.expiry.signature` where the signature is 64 lowercase hexadecimal characters representing HMAC-SHA256 of the first three parts joined by dots.

2. **Valid claim IDs match the pattern `EXP-\d+`** (like EXP-0035), valid decisions are exactly "approve" or "reject", and expiry is a string of 1-12 digits (seconds since 1970, UTC).

3. **Signature timing-safe comparison:** Always use `hmac.compare_digest()` to compare signatures, never `==`, to prevent timing attacks where an attacker could learn parts of a valid signature by measuring how long the comparison takes.

4. **First click wins uses one guarded UPDATE:** The WHERE clause will be `claim_id = ? AND status = 'manager_review'`, and the cursor's rowcount (number of rows changed) tells us if this was the first click (1) or not (0). No separate read operation before the write.

5. **record_decision() doesn't commit:** `approvals.py` manages the transaction, so this function only executes the UPDATE and returns whether it succeeded.

6. **check_token() validates form, signature, and expiry:** It returns a tuple `(outcome, claim_id, decision)` where outcome is "ok", "invalid" (bad form, bad signature), or "expired" (time is at or after expiry). For "invalid", claim_id and decision are empty strings.

7. **The key is bytes, payload is string:** The `sign()` function takes the payload as a string, encodes it to UTF-8, and signs it with the key (which is already bytes).

[Answer]: These assumptions are correct based on the given files. Proceed with the requirements.
