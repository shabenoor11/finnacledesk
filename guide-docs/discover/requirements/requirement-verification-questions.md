# Requirements Verification Questions

## Question 1: Rule text boundaries
When extracting a rule's text, should we include the rule's own heading (e.g., "### FIN-001 Meals") in the text field, or only the content that follows it?

**Options:**
- A. Include the heading in the `text` field
- B. Exclude the heading from the `text` field (recommended)
- C. Include it in `text` but remove it from `full_content`
- D. Other (please describe)

**Recommendation:** B. The `full_content` field already combines `rule_id`, `title`, and `text`, so the heading would be redundant in `text`. The docstring says "text runs from the end of its heading," which means after the heading.

[Answer]: B

---

## Question 2: Whitespace handling in rule text
How should we handle leading/trailing whitespace in a rule's text?

**Options:**
- A. Keep all whitespace exactly as it appears
- B. Strip leading and trailing whitespace only (recommended)
- C. Normalize all whitespace (collapse multiple spaces)
- D. Other (please describe)

**Recommendation:** B. Stripping makes the text cleaner for embedding and display, while preserving the internal formatting of lists and paragraphs.

[Answer]:B

---

## Question 3: Search score when distance is negative or >1
Chroma can return distances slightly outside [0, 1] due to floating-point precision. How should we handle this when converting distance to score (score = 1 - distance)?

**Options:**
- A. Clamp the score to [0, 1] using max(0, min(1, score)) (recommended)
- B. Return the raw score even if outside [0, 1]
- C. Raise an error if distance is outside [0, 1]
- D. Other (please describe)

**Recommendation:** A. The docstring specifies "a score from 0 to 1", and clamping handles floating-point edge cases gracefully.

[Answer]:A

---

## Question 4: Rule ID extraction order in reply
When a reply mentions the same rule ID multiple times (e.g., "FIN-001 says X. Also see FIN-001."), should we return it once or multiple times?

**Options:**
- A. Return each rule ID only once, in order of first mention (recommended)
- B. Return duplicate IDs for each mention
- C. Return IDs sorted alphabetically
- D. Other (please describe)

**Recommendation:** A. The docstring says "in the order the reply first names them," which implies one entry per ID, preserving the order they're introduced.

[Answer]:A

---

## Question 5: Case sensitivity for rule ID matching
Should we match rule IDs case-sensitively (FIN-001 vs fin-001)?

**Options:**
- A. Case-sensitive matching only (FIN-001 matches, fin-001 does not) (recommended)
- B. Case-insensitive matching (both match)
- C. Convert all IDs to uppercase before matching
- D. Other (please describe)

**Recommendation:** A. The handbook uses uppercase consistently (FIN-001, AUTO-001), and the given `RULE_ID` pattern in `handbook_search.py` matches only uppercase letters: `r"\b[A-Z]+-\d{3}\b"`.

[Answer]:A

---

## Question 6: Empty search results
If Chroma returns fewer than TOP_K results (or zero results), what should `search()` return?

**Options:**
- A. Return whatever Chroma found, even if it's an empty list (recommended)
- B. Raise an error if no results found
- C. Return a default "no match" passage
- D. Other (please describe)

**Recommendation:** A. The handler in `handler.py` already checks if `passages` is empty, so `search()` should simply return what it finds.

[Answer]:A

---

## Assumptions
1. The handbook structure is stable: each rule starts with a heading matching `RULE_ID_PATTERN` and ends at the next heading or end of text.
2. Chroma's `query()` method returns results with `distances` in a nested list format (based on the library's API).
3. The `RULE_ID` regex in `handbook_search.py` correctly matches all valid rule IDs in the handbook.
4. Rule IDs mentioned by Gemini in the reply will always be in the standard format (e.g., FIN-001, not "fin001" or "FIN001").
