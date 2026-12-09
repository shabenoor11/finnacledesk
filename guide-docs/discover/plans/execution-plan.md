# Module 2: Execution Plan

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**Current state:** Function raises `NotImplementedError`  
**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (### **FIN-001 Meals**)
- Extract rule_id (group 1) and title (group 2) from each match
- For each rule, capture text from end of its heading to start of next heading (or end of handbook)
- Strip whitespace from text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: `rule_id`, `title`, `text`, `full_content`

**Testing:** Existing tests `test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text` will verify correct parsing.

### 2. `handbook_search.py` - Implement `search()`
**Current state:** Function raises `NotImplementedError`  
**Changes:**
- Call `embed_question(question)` to get the question's vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[vector], n_results=TOP_K)` to find closest passages
- Extract results from Chroma's nested list format
- For each result, build a dict with `rule_id`, `title`, `text`, `source` (from metadata) and `score` (1 - distance, clamped to [0, 1])
- Return list of passage dicts, best match first

**Testing:** `test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields` will verify search works correctly.

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**Current state:** Function raises `NotImplementedError`  
**Changes:**
- Extract all rule IDs from passages into a set for fast lookup
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply, in order
- Filter to keep only IDs that appear in the passages set
- Remove duplicates while preserving order (first mention wins)
- Return filtered list of rule IDs

**Testing:** `test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source` will verify filtering works.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py` (the live test will be skipped since it needs a real index)
2. **Index building:** `uv run build_index.py` to verify 12 rules are indexed
3. **End-to-end test 1:** `uv run ask.py "What is my meal limit?" --as E012` to check FIN-001 is cited
4. **End-to-end test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012` to verify made-up rule is not cited
5. **Code quality:** `uv run check.py` to ensure formatting and style pass

## What We Will NOT Do

- Change `open_collection()`, `embed_question()`, `embed_passages()`, or the download/cleaning logic in `build_index.py`
- Modify `handler.py`, `main.py`, or the UI
- Change the locked test file `tests/test_module2.py`
- Alter the pinned `chromadb==1.5.9` dependency
- Add new features beyond the three required functions

## Implementation Order

1. **First:** `split_into_rules()` - needed to build the index
2. **Second:** `search()` - needed to query the index
3. **Third:** `found_rule_ids()` - filters search results for the handler

This order allows testing each piece as it's completed: split → build index → search → filter.
