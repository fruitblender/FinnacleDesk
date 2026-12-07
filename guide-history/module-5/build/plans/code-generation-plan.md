# Module 5: Code Generation Plan

## Steps

### Step 1: Add imports to links.py
- [x] Add `import hmac` at the top of the file
- [x] Add `import hashlib` at the top of the file
- [x] Add `import re` at the top of the file for pattern validation

### Step 2: Implement sign() function
- [x] Remove the `raise NotImplementedError` line
- [x] Encode the payload to UTF-8 bytes: `payload_bytes = payload.encode('utf-8')`
- [x] Create the HMAC: `h = hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the hexdigest: `return h.hexdigest()`

### Step 3: Implement make_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Build the payload from the first three parts: `payload = f"{claim_id}.{decision}.{expires_at}"`
- [x] Call sign() to get the signature: `signature = sign(payload, key)`
- [x] Return the complete token: `return f"{payload}.{signature}"`

### Step 4: Implement check_token() function
- [x] Remove the `raise NotImplementedError` line
- [x] Split the token by dots and check for exactly 4 parts: `parts = token.split(".")` and `if len(parts) != 4: return ("invalid", "", "")`
- [x] Unpack the parts: `claim_id, decision, expiry_str, provided_signature = parts`
- [x] Validate claim_id matches pattern `^EXP-\d+$`: `if not re.match(r"^EXP-\d+$", claim_id): return ("invalid", "", "")`
- [x] Validate decision is "approve" or "reject": `if decision not in ("approve", "reject"): return ("invalid", "", "")`
- [x] Validate expiry matches pattern `^\d{1,12}$`: `if not re.match(r"^\d{1,12}$", expiry_str): return ("invalid", "", "")`
- [x] Validate signature matches pattern `^[0-9a-f]{64}$`: `if not re.match(r"^[0-9a-f]{64}$", provided_signature): return ("invalid", "", "")`
- [x] Recompute the signature: `payload = f"{claim_id}.{decision}.{expiry_str}"` and `computed_signature = sign(payload, key)`
- [x] Compare signatures using timing-safe comparison: `if not hmac.compare_digest(computed_signature, provided_signature): return ("invalid", "", "")`
- [x] Check expiry: `if now >= int(expiry_str): return ("expired", claim_id, decision)`
- [x] Return success: `return ("ok", claim_id, decision)`

### Step 5: Implement record_decision() function
- [x] Remove the `raise NotImplementedError` line
- [x] Execute the guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'", (new_status, claim_id))`
- [x] Check the rowcount: `return cursor.rowcount == 1`

### Step 6: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` to verify the module tests pass
- [x] Run `uv run pytest` to verify all tests pass including earlier modules
- [x] Run `uv run approvals.py list` to show waiting claims with links
- [x] Run `uv run approvals.py decide "<approve link>"` twice to test first-click-wins
- [x] Run `uv run check.py` to verify all project checks pass
