# Requirement Verification Questions: Module 2

## Questions

### Q1: When a rule's text is extracted, should blank lines between paragraphs within the rule be kept or removed?

**A.** Keep blank lines exactly as they appear (preserve formatting)  
**B.** Remove all blank lines (single continuous text block)  
**C.** Normalize to single blank line between paragraphs  
**D.** Trim leading/trailing whitespace only, keep internal formatting  
**E.** Other (please describe)

**Recommended: D** - The text should have only leading and trailing spaces trimmed, keeping the handbook's internal paragraph structure as it is, so a Finance person can recognize it.

[Answer]: d

---

### Q2: If the handbook has a heading that looks like a rule (### **FIN-XXX Title**) but the pattern doesn't quite match (extra spaces, missing asterisks, etc.), what should happen?

**A.** Skip it completely (strict pattern match only)  
**B.** Try to parse it anyway with relaxed matching  
**C.** Log a warning and skip it  
**D.** This situation should not exist in the given handbook  
**E.** Other (please describe)

**Recommended: A** - The given `RULE_ID_PATTERN` is strict, and the prompt says to use it exactly. The saved handbook is clean, so only headings that match are rules.

[Answer]: a

---

### Q3: For the search scores, if Chroma returns a negative distance (which should not happen with cosine distance, but could due to floating-point errors), how should it be handled?

**A.** Clamp to 0 (minimum score is 0)  
**B.** Take absolute value  
**C.** Raise an error  
**D.** This won't happen, no special handling needed  
**E.** Other (please describe)

**Recommended: A** - The requirement says "kept between 0 and 1", so any negative should become 0, and any above 1 should become 1 (clamping).

[Answer]: a

---

### Q4: When extracting rule IDs from the reply in `found_rule_ids()`, should the function be case-sensitive?

**A.** Yes, only exact case matches (FIN-001, not fin-001)  
**B.** No, accept any case (fin-001 matches FIN-001)  
**C.** The LLM always returns uppercase, no handling needed  
**D.** Convert everything to uppercase for comparison  
**E.** Other (please describe)

**Recommended: A** - The pattern `RULE_ID` in handbook_search.py is `r"\b[A-Z]+-\d{3}\b"`, which only matches uppercase, and that matches the handbook format. The LLM should return uppercase IDs, and if it doesn't, we don't match them.

[Answer]: a

---

### Q5: If the same rule ID appears multiple times in the reply (e.g., "FIN-001 says X. Also see FIN-003 and FIN-001."), should `found_rule_ids()` return it once or multiple times?

**A.** Return each ID only once (deduplicate, keeping first occurrence order)  
**B.** Return every occurrence (duplicates allowed)  
**C.** Return in sorted order instead of reply order  
**D.** This situation won't happen  
**E.** Other (please describe)

**Recommended: A** - The requirement says "in the order the reply first names them", which means first occurrence. Deduplication makes sense so the citations list doesn't repeat a source.

[Answer]: a

---

### Q6: When a rule is the last one in the handbook (no next heading after it), should its text run to the absolute end of the file, or stop at some earlier point (e.g., before trailing whitespace)?

**A.** Run to absolute end of file (include any trailing whitespace)  
**B.** Stop before any trailing blank lines or whitespace  
**C.** Run to end, then trim the resulting text  
**D.** The handbook ends cleanly, no special handling needed  
**E.** Other (please describe)

**Recommended: C** - Each rule's text gets trimmed anyway (from the requirement "with spaces trimmed"), so capture to the end of the handbook, then trim.

[Answer]: c

---

## Assumptions

1. **The saved handbook is well-formed**: Every rule follows the exact pattern `### **FIN-XXX Title**` after cleaning, with no malformed headings.

2. **Chroma is configured correctly**: The collection already uses cosine distance (set in `build_index.py` with `"hnsw:space": "cosine"`), so the query results will have cosine distances.

3. **TOP_K is sufficient**: The constant `TOP_K = 5` is already defined in `handbook_search.py`, and is the right number of passages to return.

4. **Empty results are possible**: If the index is empty or the query fails, `search()` should return an empty list rather than raising an error (graceful degradation).

5. **Rule order matters**: The handbook rules should be returned in the order they appear in the document when split, maintaining the handbook's structure.

6. **The full_content format is strict**: The requirement says `full_content = f"{rule_id} {title}\n\n{text}"`, so that exact format with two newlines must be followed.
