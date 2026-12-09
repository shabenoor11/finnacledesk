# Module 2 Code Generation Plan

## Function 1: `split_into_rules(text)` in `build_index.py`

- [x] **Step 1:** Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings. The pattern captures `(rule_id, title)` in groups 1 and 2.
- [x] **Step 2:** Collect all matches into a list so we can access them by index.
- [x] **Step 3:** For each match, extract `rule_id = match.group(1)` and `title = match.group(2)`.
- [x] **Step 4:** Calculate where the rule text starts: `start = match.end()` (right after the heading).
- [x] **Step 5:** Calculate where the rule text ends: if there's a next match, `end = next_match.start()`, otherwise `end = len(text)` (end of handbook).
- [x] **Step 6:** Extract `text = text[start:end].strip()` to get the rule body, with leading/trailing whitespace removed.
- [x] **Step 7:** Build `full_content = f"{rule_id} {title}\n\n{text}"` (the format that gets embedded).
- [x] **Step 8:** Append `{"rule_id": rule_id, "title": title, "text": text, "full_content": full_content}` to the results list.
- [x] **Step 9:** Return the list of rule dicts.

**Why this approach:** Regex `finditer()` gives us the position of each heading. By comparing consecutive positions, we can slice the text between headings without accidentally including the next rule's heading. This matches how the handbook is structured: each rule owns everything until the next `###` heading.

---

## Function 2: `search(question)` in `handbook_search.py`

- [x] **Step 1:** Call `embedding = embed_question(question)` to get the question's vector.
- [x] **Step 2:** Call `collection = open_collection()` to get the Chroma collection.
- [x] **Step 3:** Get the collection size: `count = collection.count()`.
- [x] **Step 4:** Calculate how many results to request: `n_results = min(TOP_K, count)`. This prevents Chroma from raising an error when the index has fewer than TOP_K documents.
- [x] **Step 5:** Query Chroma: `results = collection.query(query_embeddings=[embedding], n_results=n_results)`.
- [x] **Step 6:** Extract the lists from results: `ids = results["ids"][0]`, `distances = results["distances"][0]`, `metadatas = results["metadatas"][0]`.
- [x] **Step 7:** Build the passages list by zipping ids, distances, and metadatas together. For each tuple `(id, distance, metadata)`:
  - Extract fields from metadata: `rule_id = metadata["rule_id"]`, `title = metadata["title"]`, `text = metadata["text"]`, `source = metadata["source"]`.
  - Convert distance to score: `score = max(0.0, 1.0 - distance)`.
  - Append `{"rule_id": rule_id, "title": title, "text": text, "source": source, "score": score}` to passages list.
- [x] **Step 8:** Return the passages list.

**Why this approach:** Chroma's `query()` returns three parallel lists (ids, distances, metadatas), all in best-first order. We zip them together to build our passage dicts. The score formula `max(0.0, 1.0 - distance)` converts cosine distance (0 = same direction, 2 = opposite) to a similarity score (1 = identical, 0 = unrelated), clamped to [0, 1].

---

## Function 3: `found_rule_ids(reply, passages)` in `handbook_search.py`

- [x] **Step 1:** Use `RULE_ID.findall(reply)` to extract all rule IDs the reply mentions. This returns a list of ID strings in the order they appear.
- [x] **Step 2:** Build a set of IDs from passages: `found_ids = {p["rule_id"] for p in passages}`. This allows O(1) lookup.
- [x] **Step 3:** Create an empty result list and an empty set to track which IDs we've already added (for deduplication).
- [x] **Step 4:** Iterate through the IDs from step 1. For each ID:
  - If the ID is in `found_ids` (the search returned it) AND we haven't added it yet (not in the seen set):
    - Add it to the result list.
    - Add it to the seen set.
- [x] **Step 5:** Return the result list.

**Why this approach:** `findall()` preserves the order IDs appear in the reply. The set intersection ensures we only return IDs that the search actually found. Tracking "seen" IDs ensures each ID appears at most once, even if the reply mentions FIN-001 multiple times.

---

## Testing Strategy

After implementing each function, I'll run its unit tests before moving to the next:
1. Implement `split_into_rules()` → run `pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `::test_each_rule_has_its_id_title_and_text`
2. Implement `search()` → run `pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `::test_passages_are_best_first_with_all_their_fields`
3. Implement `found_rule_ids()` → run `pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `::test_a_made_up_rule_is_never_shown_as_a_source`
4. Run full test suite: `uv run pytest tests/test_module2.py`
5. Build the index: `uv run build_index.py` (should end with "Rules indexed: 12")
6. Test end-to-end: `uv run ask.py` commands and `uv run check.py`
