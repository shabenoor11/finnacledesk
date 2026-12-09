# Module 2: Requirements

## Goal
Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions from the company handbook instead of from Gemini's general knowledge. The Finance team must be able to verify every answer, so the desk shows as sources only the rule IDs that the search actually found—never a made-up ID such as FIN-099.

## Functional Requirements

### FR1: Split handbook into searchable rules
The handbook must be split into one passage per rule (12 rules total), each with its rule ID (e.g., FIN-001), title (e.g., "Meals"), the rule's text, and a combined `full_content` field for embedding. A rule's text runs from the end of its heading to the start of the next heading, with leading and trailing whitespace stripped.

**How tested:** `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` checks that 12 rules are extracted, each with a valid ID. `test_each_rule_has_its_id_title_and_text` verifies FIN-001 has its title "Meals", its text includes "2,500" (the Grade 3 limit), and does not include "FIN-003" (the next rule's text is separate).

### FR2: Find relevant passages by meaning
Given a question, the system searches the handbook using semantic similarity (embeddings and cosine distance) and returns the TOP_K (5) closest passages, best match first. Each passage includes its rule ID, title, text, source, and a similarity score from 0 (unrelated) to 1 (identical meaning).

**How tested:** `test_the_closest_rule_comes_first` checks that "How many days do I have to claim?" finds FIN-003 (the submission deadline rule) first with a score above 0.99. `test_passages_are_best_first_with_all_their_fields` verifies that scores decrease monotonically and all fields are present.

### FR3: Show only verified sources
The desk shows as sources only the rule IDs that (1) the reply mentions AND (2) the search actually found. A rule ID that Gemini invents (such as FIN-099, which does not exist in the handbook) is never shown as a citation, even if the reply mentions it. Rule IDs appear in the order the reply first names them, with no duplicates.

**How tested:** `test_only_rule_ids_the_search_found_are_kept` checks that if the search found FIN-001 and FIN-003, but the reply mentions FIN-099 and FIN-001, only FIN-001 is kept. `test_a_made_up_rule_is_never_shown_as_a_source` runs the full handler with a reply that cites FIN-099: the citations list must exclude it.

## Guardrails

### GR1: No secrets in output or logs
API keys in `.env` must never appear in console output, logs, test results, or the vector index. The code never opens, prints, or searches `.env` directly.

**How enforced:** No function reads `.env`; `dotenv` loads it. Before commit, `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` checks staged files for key patterns, printing only file names.

### GR2: No hallucinated sources
A rule ID not in the search results is never shown to the user, even if Gemini's reply names it. This prevents the Finance team from wasting time looking up non-existent rules.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the search's passage list. Only IDs in both lists are returned. The handler uses this filtered list to build the citations, so a made-up ID such as FIN-099 never reaches the user.

### GR3: Keep existing code and dependencies unchanged
The given helpers (`open_collection()`, `embed_question()`, the download, the embedding, `handler.py`, `main.py`, `ui/`), the locked test file (`tests/test_module2.py`), and the pinned `chromadb` version (1.5.9) must not change.

**How enforced:** Code review during the execution plan and code generation plan stages. Only `split_into_rules()`, `search()`, and `found_rule_ids()` are modified.

## Success Criteria Summary
1. `uv run pytest tests/test_module2.py` passes all tests (the live test is skipped).
2. `uv run build_index.py` outputs "Rules indexed: 12".
3. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only rules the reply actually names.
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (since it doesn't exist).
5. `uv run check.py` passes every line (code formatting and style checks).
