# Module 2 — Requirements Questions

## Student's answers

1. **Where does each rule's text end?**  
   From the end of its heading to the next rule heading, or to the end of the handbook.

2. **What about a section with no valid rule ID?**  
   Skip it.

3. **How is Chroma's distance turned into a score?**  
   1 minus the cosine distance, kept between 0 and 1.

4. **What if the reply names the same rule ID twice?**  
   Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

5. **Should rule IDs match case-sensitively?**  
   Yes, an exact match, as the given RULE_ID pattern in handbook_search.py does.

6. **What if the search finds nothing, or the index is empty?**  
   Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

7. **In what order should the passages come back?**  
   Best first, in the order Chroma returns them.

## Assumptions

- The handbook has exactly 12 rules after cleaning, all matching the RULE_ID_PATTERN.
- `split_into_rules()` receives text that has already been cleaned by `clean_markdown()`.
- `search()` calls `open_collection()` and `embed_question()` fresh on every call.
- Chroma's `query(n_results=n)` fails if n exceeds the collection size, so I must ask for `min(TOP_K, collection.count())`.
- `found_rule_ids()` uses the `RULE_ID` regex already defined in `handbook_search.py`.
- The module's scope is exactly three function bodies. No new files, no changes to given code.
