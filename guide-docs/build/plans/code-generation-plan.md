# Module 2: Code Generation Plan

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule heading matches
- [x] For each match, extract `rule_id` (group 1) and `title` (group 2)
- [x] Calculate start position: `match.end()` (right after the heading line)
- [x] Calculate end position: start of next match, or `len(text)` for the last rule
- [x] Extract `text` slice from start to end, then `.strip()` to remove whitespace
- [x] Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with `rule_id`, `title`, `text`, `full_content` to results list
- [x] Return the list of rule dicts

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[vector], n_results=TOP_K)`
- [x] Extract `ids`, `distances`, and `metadatas` from query result (all are nested lists)
- [x] Iterate over results using `zip(ids[0], distances[0], metadatas[0])`
- [x] For each result, calculate `score = max(0.0, min(1.0, 1.0 - distance))` to clamp to [0, 1]
- [x] Build passage dict with `rule_id`, `title`, `text`, `source` from metadata, plus `score`
- [x] Return list of passage dicts (already in best-first order from Chroma)

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract rule IDs from passages into a set: `{p["rule_id"] for p in passages}`
- [x] Use `RULE_ID.findall(reply)` to find all IDs mentioned in the reply, in order
- [x] Filter the found IDs to keep only those in the passages set
- [x] Remove duplicates while preserving order using a seen set and list comprehension
- [x] Return the filtered list of unique rule IDs in order of first mention

## Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Run `uv run build_index.py` and verify output ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and check FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no citation for FIN-099
- [x] Run `uv run check.py` and confirm all checks pass

## Implementation Notes

**Why this order?** Each function depends on the previous one working:
- `split_into_rules()` must work before we can build an index
- `search()` needs an index to query
- `found_rule_ids()` filters search results

**Chroma's query format:** The query result is a dict with nested lists. For a single query:
```python
{
    'ids': [['FIN-003', 'FIN-001', ...]],      # outer list = queries, inner = results
    'distances': [[0.01, 0.15, ...]],          # cosine distances, lower = more similar
    'metadatas': [[{...}, {...}, ...]],        # one dict per result
}
```
We access the first element `[0]` of each to get results for our single query.

**Score calculation:** Chroma returns cosine distance (0 = identical). We want similarity score (1 = identical), so we use `1 - distance`. Clamping handles rare floating-point edge cases where distance might be slightly negative or >1.

**Preserving order without duplicates:** Use a pattern like:
```python
seen = set()
result = []
for id in found_ids:
    if id not in seen:
        seen.add(id)
        result.append(id)
```
Or the equivalent list comprehension with a helper.
