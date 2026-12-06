# Code Generation Plan: Module 2

## Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate the start position of each rule's text (end of the heading line)
- [x] For each rule, find where its text ends (start of next heading, or end of file for last rule)
- [x] Extract the text slice, strip leading/trailing whitespace
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection: `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: ids, distances, and metadatas from the query result
- [x] For each result, build a dict with rule_id, title, text, source (from metadata) and score
- [x] Calculate score as `max(0.0, min(1.0, 1 - distance))` to clamp between 0 and 1
- [x] Return the list of passage dicts (already in best-first order from Chroma)

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Build a set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- [x] Filter extracted IDs to keep only those in the found set
- [x] Deduplicate the filtered list while preserving first-occurrence order (using dict.fromkeys() trick)
- [x] Return the filtered, deduplicated list

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Run `uv run build_index.py` and verify it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and confirm all lines PASS
