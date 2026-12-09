# Module 2 Requirements: RAG over the Finance Handbook

## Goal

FinnacleDesk answers Finance questions from the company handbook, not from Gemini's memory. The desk searches the handbook for the closest rules, gives them to Gemini as context, and shows only the rules the search actually found as sources. A rule ID Gemini invents (like FIN-099) must never appear as a citation.

## Functional Requirements

### FR1: Split the handbook into 12 searchable rule passages

`split_into_rules(text)` in `build_index.py` parses the cleaned handbook text and returns a list of dicts, one per rule, in handbook order. Each dict has:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's body text, from the end of its heading to the start of the next heading (or end of handbook)
- `full_content`: the text that is embedded, formatted as `"{rule_id} {title}\n\n{text}"`

Sections without a valid rule ID heading are skipped. The handbook preamble before FIN-001 is not a rule and is discarded.

**Tested by:** `test_the_handbook_splits_into_its_12_rules()` and `test_each_rule_has_its_id_title_and_text()`

---

### FR2: Search returns the 5 closest rules, best first

`search(question)` in `handbook_search.py` embeds the question using `embed_question()`, queries the Chroma collection via `open_collection()`, and returns up to TOP_K (5) passages, best match first. Each passage dict has:
- `rule_id`, `title`, `text`, `source` (from Chroma metadata)
- `score`: how similar the passage is to the question, from 0 (unrelated) to 1 (identical). Score = `max(0.0, 1.0 - distance)`, where distance is Chroma's cosine distance.

If the index has fewer than TOP_K documents, return all of them (ask Chroma for `min(TOP_K, collection.count())` results). If the search finds nothing, return an empty list.

**Tested by:** `test_the_closest_rule_comes_first()`, `test_passages_are_best_first_with_all_their_fields()`, `test_live_the_meal_question_finds_fin_001()` (live test, skipped unless RUN_LIVE=1)

---

### FR3: Filter out rule IDs Gemini invents

`found_rule_ids(reply, passages)` in `handbook_search.py` extracts all rule IDs the reply mentions (using the `RULE_ID` regex pattern already defined) and returns only those that appear in `passages`, in the order the reply first mentions them. Each ID appears at most once.

This is plain Python string processing — no AI call. A rule ID the search didn't return (like FIN-099 when only FIN-001 and FIN-003 were found) is never in the result.

**Tested by:** `test_only_rule_ids_the_search_found_are_kept()`, `test_a_made_up_rule_is_never_shown_as_a_source()`

---

## Guardrails

**G1: Invented rule IDs never appear as sources**  
`found_rule_ids()` acts as a gate: only IDs that the search returned can pass through. `handler.py` uses this result to build the citations list, so a hallucinated ID like FIN-099 is filtered out before the user sees it. This protects the Finance team's ability to audit answers against the handbook.

**G2: No changes to given code**  
The three functions are the only deliverables. `handler.py`, the given helpers in `build_index.py` and `handbook_search.py`, the test file, and all library versions remain as they are. This keeps the module scoped and predictable.

**G3: Keys stay in .env**  
Gemini and LangSmith keys remain in `.env` and are never printed, logged, or written to other files. The tests use a fake embedder and need no key.

---

## How Each Requirement is Tested

- **FR1:** Two unit tests in `test_module2.py` check that the saved handbook splits into exactly 12 rules, each with the correct structure. The FIN-001 test verifies that a rule's text stops at the next heading.
- **FR2:** Unit tests with a 4-rule fake index verify that the closest passage comes first, all fields are present, scores are between 0 and 1, and results are sorted best-first. The live test (opt-in) confirms "What is my meal limit?" finds FIN-001 in the top 3 using the real index.
- **FR3:** Two unit tests confirm that only IDs from `passages` are returned, and that a reply mentioning FIN-099 (not in the search results) produces citations for FIN-001 only.
- **End-to-end:** `uv run build_index.py` must end with "Rules indexed: 12". Two `ask.py` commands verify the meal question cites FIN-001 and the FIN-099 question shows no citation. `uv run check.py` confirms the index exists and all endpoints work.
