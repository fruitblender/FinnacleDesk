# Module 5: Requirements

## Goal

Implement four functions in `links.py` that enable secure manager approval links with "first click wins" logic. The manager receives Approve and Reject links for claims waiting for review; clicking a link opens a confirmation page, and pressing Confirm records the decision. Each link carries a cryptographic signature that prevents forgery or tampering, and concurrent clicks on the same claim are handled safely so only the first decision is recorded.

## Functional Requirements

### FR1: Create HMAC-SHA256 signatures
The `sign(payload, key)` function creates a signature of the payload string using HMAC-SHA256 with the given key. The payload is encoded as UTF-8, and the signature is returned as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` checks that the signature for a known input matches the expected value, that different payloads and keys produce different signatures, and that all characters are valid hex.

### FR2: Build tokens with embedded signatures
The `make_token(claim_id, decision, expires_at, key)` function builds a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots. For example: `EXP-0035.approve.1795755245.c4cc7040...`.

**How tested:** `test_a_good_link_works()` creates a token and verifies it has the correct structure (four dot-separated parts starting with the claim ID and decision).

### FR3: Validate tokens and reject tampering
The `check_token(token, key, now)` function validates a token and returns `(outcome, claim_id, decision)`. The outcome is:
- `"invalid"` if the token has the wrong form (claim ID doesn't match `EXP-\d+`, decision isn't "approve" or "reject", expiry isn't 1-12 digits, signature isn't 64 hex characters) or if the signature doesn't match. For invalid tokens, claim_id and decision are empty strings.
- `"expired"` if the current time `now` is at or after the expiry timestamp.
- `"ok"` if the token is well-formed, the signature matches, and it hasn't expired.

Signatures are compared using `hmac.compare_digest()`, never `==`, so the comparison takes constant time regardless of how many characters match. This prevents timing attacks where an attacker measures response time to guess parts of a valid signature.

**How tested:** `test_a_changed_letter_is_refused()` changes one character in various parts of a valid token and confirms each is rejected. `test_a_link_signed_with_another_key_is_refused()` verifies that a token signed with a different key is invalid. `test_a_badly_formed_token_is_refused()` checks malformed tokens. `test_an_expired_link_is_refused()` confirms that links at or past their expiry time are marked expired, not invalid.

### FR4: Record decisions with "first click wins"
The `record_decision(conn, claim_id, new_status)` function records the manager's decision only if the claim is still waiting. It executes one UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The function returns True if the UPDATE changed a row (this click was first) or False if no rows changed (someone already decided). The function does not commit; `approvals.py` manages the transaction.

This design handles concurrent clicks safely. If the manager clicks Approve twice, or clicks both Approve and Reject at nearly the same moment, only the first request to reach the UPDATE will find `status = 'manager_review'`. The second request finds the status already changed, so the WHERE clause doesn't match and rowcount is zero.

**How tested:** `test_the_first_click_records_the_decision()` clicks once and verifies the status and decided_by are updated. `test_a_second_click_changes_nothing()` clicks twice with different decisions and confirms the second click returns False and the status stays from the first click. `test_a_claim_that_is_not_waiting_is_never_changed()` verifies that a claim with status other than 'manager_review' is never changed, even if `record_decision()` is called.

## Guardrails

### G1: Links cannot be forged or altered
**What must never happen:** An attacker cannot create a valid approval link without knowing the secret key, and changing any part of a valid link (the claim ID, the decision, the expiry, or any character of the signature) makes it invalid.

**How code enforces it:** The signature is HMAC-SHA256 of `claim_id.decision.expires_at`, using a secret key stored in `data/approval.key` that never leaves the server. The HMAC construction is cryptographically secure: without the key, an attacker cannot create a valid signature for a different payload. The `check_token()` function recomputes the signature and uses `hmac.compare_digest()` to compare it against the token's signature. Any change to the payload or signature breaks the match.

**How tested:** `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` verify that tampering is detected.

### G2: Only the first decision is recorded
**What must never happen:** If the manager clicks twice on the same claim, or clicks both Approve and Reject, the second click must not change the decision, even if both requests arrive at the same moment (a race condition).

**How code enforces it:** The `record_decision()` function uses one guarded UPDATE statement whose WHERE clause includes `status = 'manager_review'`. SQLite's transaction isolation guarantees that only one concurrent UPDATE can find the status still set to 'manager_review' and change it. The first request changes the status to 'approved' or 'rejected', so the second request's WHERE clause no longer matches and rowcount is 0. No separate read-then-write: everything happens in one atomic UPDATE.

**How tested:** `test_a_second_click_changes_nothing()` calls `record_decision()` twice and verifies the second call returns False and the status remains from the first click.

### G3: The secret key never leaks
**What must never happen:** The secret key must never appear in logs, error messages, committed files, or terminal output.

**How code enforces it:** The key is loaded only inside `approvals.py` and passed as a bytes argument to the `links.py` functions. Those functions use it only for signing and comparison; they never print, log, or return it. The key file `data/approval.key` is already in `.gitignore`.

**How tested:** Manual review during code generation and the key check at Finish (`git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` finds nothing in staged files).
