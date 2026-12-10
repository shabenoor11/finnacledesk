# Module 2 Execution Plan

## Files to Change

### 1. `build_index.py` — Fill `split_into_rules()`
**What:** Parse the cleaned handbook text and extract 12 rules.  
**How:** Use `RULE_ID_PATTERN.finditer()` to find all headings. For each match, extract the rule_id and title from the groups, then slice the text from the end of the heading to the start of the next heading (or end of string). Build the `full_content` string and return a list of dicts.  
**Why this order:** This must be done first because the index-building script needs it to generate embeddings and store passages in Chroma.

### 2. `handbook_search.py` — Fill `search()`
**What:** Embed the question, query Chroma, convert distances to scores, return passages.  
**How:** Call `embed_question(question)` to get the query vector. Call `open_collection()` to get the Chroma collection. Query with `collection.query(query_embeddings=[embedding], n_results=min(TOP_K, collection.count()))`. Extract ids, distances, and metadatas from the result. Build a list of passage dicts with `rule_id`, `title`, `text`, `source` from metadata, and `score = max(0.0, 1.0 - distance)`. Return the list.  
**Why this order:** The index must exist (from step 1) before this can be tested end-to-end, but the function can be written and unit-tested with the fake index immediately.

### 3. `handbook_search.py` — Fill `found_rule_ids()`
**What:** Extract rule IDs from the reply, filter to only those in passages, preserve reply order.  
**How:** Use `RULE_ID.findall(reply)` to get all IDs the reply mentions. Build a set of IDs from `passages` for fast lookup. Iterate through the found IDs, keeping only those in the passage set, and deduplicate (track seen IDs). Return the filtered list.  
**Why this order:** This is independent of the index and can be written last. It's pure Python logic with no external calls.

---

## Tests to Write

No new test files. All tests are in the locked `tests/test_module2.py`. I will run:
- `uv run pytest tests/test_module2.py` to verify all three functions.
- `uv run build_index.py` to verify the index builds with 12 rules.
- `uv run ask.py "What is my meal limit?" --as E012` to verify FIN-001 is cited.
- `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify FIN-099 is not cited.
- `uv run check.py` to verify the handbook index exists and all endpoints work.

---

## What Will Not Be Done

- No changes to `handler.py`, `main.py`, `ui/`, `gemini_client.py`, `ask.py`, or `check.py`.
- No changes to the given helpers in `build_index.py` (download, clean, embed, build_index) or `handbook_search.py` (open_collection, embed_question).
- No changes to `tests/test_module2.py` (locked).
- No new test files (the existing tests are comprehensive).
- No caching layer for search results (out of scope).
- No UI changes to display confidence levels or passage snippets (Module 2 displays citations only).
- No adjustments to the embedding model or Chroma settings (already configured).

---

## Units of Work

This is **one unit of work**: implement three function bodies that work together to enable RAG. All three must be complete before the end-to-end tests (build_index, ask.py commands) will pass, but each function has its own unit tests that can pass independently.

**Order of implementation:**
1. `split_into_rules()` — test with `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`
2. `search()` — test with `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()`
3. `found_rule_ids()` — test with `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()`
4. Run `build_index.py` and end-to-end tests
