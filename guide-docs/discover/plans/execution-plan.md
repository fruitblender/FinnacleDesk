# Execution Plan: Module 2

## Files to change

### 1. `build_index.py` — Fill `split_into_rules()`
**What changes:** The function `split_into_rules(text)` currently raises `NotImplementedError`. I'll implement it to:
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the handbook text
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture the text from the end of its heading to the start of the next heading (or end of file for the last rule)
- Trim leading and trailing whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

**Why:** This splits the handbook into 12 passages (one per rule) that can be embedded and stored in Chroma.

### 2. `handbook_search.py` — Fill `search()`
**What changes:** The function `search(question)` currently raises `NotImplementedError`. I'll implement it to:
- Call `embed_question(question)` to turn the question into a vector
- Call `open_collection()` to get the Chroma collection
- Call `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find the closest passages
- For each result, extract metadata (rule_id, title, text, source) and calculate score as `max(0.0, min(1.0, 1 - distance))`
- Return a list of dicts, one per passage, in the order Chroma returned them (best first)

**Why:** This finds the handbook rules most relevant to the question by semantic similarity.

### 3. `handbook_search.py` — Fill `found_rule_ids()`
**What changes:** The function `found_rule_ids(reply, passages)` currently raises `NotImplementedError`. I'll implement it to:
- Use `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the reply
- Build a set of rule IDs that the search found: `{p["rule_id"] for p in passages}`
- Filter the extracted IDs to keep only those in the found set
- Deduplicate while preserving order (first occurrence wins)
- Return the filtered list

**Why:** This ensures only real rule IDs (ones the search found) appear as sources, never made-up IDs like FIN-099.

## Tests to run

1. `uv run pytest tests/test_module2.py` — The locked test file with six tests (the live test will be skipped without RUN_LIVE=1)
2. `uv run build_index.py` — Build the index from the saved handbook; should end with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` — Should cite FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — Should show no citation for FIN-099
5. `uv run check.py` — The project's linting/validation, all lines must PASS

## What I will not do

- Change the given helpers: `download_handbook()`, `clean_markdown()`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()`
- Change `handler.py`, `main.py`, or the UI code
- Change the locked test file `tests/test_module2.py`
- Change the pinned `chromadb==1.5.9` version
- Add user stories (the module prompt doesn't ask for them)
- Add conversational memory or multi-turn chat (that's Module 1's scope, already working)
- Add confidence scoring or citation formatting in this stage (already implemented in `handler.py`)
- Add error handling beyond graceful degradation (empty list on failure)
