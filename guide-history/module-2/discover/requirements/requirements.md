# Requirements: Module 2 — RAG over the handbook

## Goal

The desk answers Finance questions from the company handbook instead of from Gemini's memory. It finds the closest handbook rules by meaning (using embeddings and cosine similarity), gives them to Gemini as context, and shows as sources only the rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Split the handbook into rules
The handbook is split into one passage per rule. Each passage has a rule_id (e.g., FIN-001), title (e.g., Meals), text (the rule's content from the end of its heading to the start of the next heading, with leading and trailing whitespace trimmed), and full_content (the text that gets embedded: `{rule_id} {title}\n\n{text}`).

**How tested:** The test `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook splits into exactly 12 rules, each with a valid ID. The test `test_each_rule_has_its_id_title_and_text()` checks that FIN-001 has the title "Meals", contains "2,500" (the Grade 3 limit), and does not contain "FIN-003" (the next rule).

### FR2: Search by meaning
A question finds the TOP_K (5) closest handbook passages by semantic similarity. Each result has rule_id, title, text, source (all from the passage's metadata), and score: how close the passage is to the question, from 0 (not similar) to 1 (identical meaning). The score is 1 minus the cosine distance that Chroma returns, clamped between 0 and 1. Results are ordered best match first.

**How tested:** With a fake embedder that points the question at FIN-003, the test `test_the_closest_rule_comes_first()` checks that FIN-003 is first with a score above 0.99. The test `test_passages_are_best_first_with_all_their_fields()` checks that scores decrease and each passage has all required fields.

### FR3: Filter out made-up rule IDs
The desk shows as sources only the rule IDs the reply mentions that the search actually found. If the reply names FIN-099 but the search never returned FIN-099, that ID is not shown as a source.

**How tested:** The test `test_only_rule_ids_the_search_found_are_kept()` checks that if the reply mentions FIN-099 and FIN-001, but the search found only FIN-001 and FIN-003, the result is `["FIN-001"]`. The test `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow: handler gets fake search results with FIN-001 and FIN-011, Gemini replies with FIN-001 and FIN-099, and the citations list only FIN-001.

## Guardrails

**G1: No secrets in code**  
API keys stay in `.env` and are never printed or logged. The key check at Finish ensures no key reaches the repository.  
**Enforced by:** Never opening or searching `.env`, and the final key check on staged files.

**G2: No hallucinated sources**  
A rule ID that Gemini invents (such as FIN-099) must never appear in the citations list, so the Finance team can trust that every source is real.  
**Enforced by:** The function `found_rule_ids()` returns only IDs that appear in both the reply and the search results (the intersection, in the order the reply names them).

**G3: Strict pattern matching**  
Only headings that match the given `RULE_ID_PATTERN` exactly are treated as rules. A malformed heading is skipped.  
**Enforced by:** Using `RULE_ID_PATTERN.finditer()` with no fallback or relaxed parsing.

**G4: Scores are honest**  
The score shown to the user is the true similarity from Chroma (1 minus cosine distance), not an inflated or made-up number.  
**Enforced by:** The formula `max(0.0, min(1.0, 1 - distance))` with no other adjustment.
