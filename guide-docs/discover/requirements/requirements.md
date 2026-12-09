# Requirements: Module 1 - The Gemini Call

## Goal
Implement `call_gemini()` so FinnacleDesk can reliably ask Gemini questions and show the real cost of each answer.

## Functional Requirements

### FR1: Make the API call
Call Gemini's `generate_content` API with the user's question and the system instruction. Use the Google GenAI client library with the API key from `.env`, sending the message text as content and the system instruction in the config.

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are sent correctly.

### FR2: Return the answer text
Extract and return Gemini's reply text from the response. If the response has no text, return an empty string.

**Test:** `test_it_returns_the_answer` verifies the reply text is returned.

### FR3: Report real token counts
Read the token counts from the response's `usage_metadata` and return them as a dict with `input_tokens`, `output_tokens`, and `total_tokens`. These numbers must come from Gemini's response, never estimated or made up - they determine the cost LangSmith reports.

**Test:** `test_it_returns_the_real_token_counts` verifies the counts are read from the response metadata and have the correct key names.

### FR4: Measure call duration
Record how long the call takes (wall-clock time from start to finish, including any retries) and return it in seconds.

**Test:** `test_it_reports_how_long_the_call_took` verifies a numeric duration is returned.

### FR5: Retry on failure
If the API call fails (network error, service unavailable, any exception), retry up to 2 more times (3 attempts total). Wait 1 second before the first retry and 2 seconds before the second retry (exponential backoff). If all 3 attempts fail, raise `GeminiAPIError` with a simple message.

**Test:** `test_a_failure_is_retried` verifies a single failure triggers a retry that succeeds. `test_it_gives_up_after_three_attempts` verifies exactly 3 attempts are made before raising the error.

## Guardrails

### G1: Protect the API key
The API key must be read from the `.env` file only (via `os.getenv()`). The key must never be printed to logs, written to any file, or exposed in error messages.

**How enforced:** The code uses `os.getenv("GEMINI_API_KEY")` and passes it directly to the client. No logging or printing of the key variable. The Finish stage includes a key check that scans staged files for leaked keys.

**Test:** Manual verification during Finish stage using the key check command.

### G2: Preserve LangSmith tracing
The `@traceable` decorator must remain unchanged so LangSmith can record each call with its model name, tokens, and calculated cost.

**How enforced:** No changes to the decorator or its metadata. The function returns a dict with `usage_metadata` in the format LangSmith expects.

**Test:** Visual inspection that the decorator line is unchanged, and `test_live_gemini_answers` (when run with `RUN_LIVE=1`) sends a real trace to LangSmith.

### G3: Use only given dependencies
No new libraries or changed versions. The implementation uses only what's already imported: `genai`, `types`, `tenacity`, and standard library modules.

**How enforced:** No changes to `pyproject.toml` or imports in `gemini_client.py`.

**Test:** The locked test file runs without import errors, and `uv run check.py` passes.

## Summary (About 300 words)

This module makes FinnacleDesk reliable and cost-aware. The `call_gemini()` function is the single point where the desk talks to Gemini's API, and it has to handle two critical needs: **reliability** and **accurate cost tracking**.

For reliability, the function retries failed calls. AI services can be temporarily busy or have network hiccups, so a single failure shouldn't break the desk. The function tries up to 3 times total, waiting longer between each attempt (exponential backoff: 1 second, then 2 seconds). This gives Gemini time to recover without hammering the service. After 3 failures, it raises a `GeminiAPIError` that `handler.py` turns into a friendly apology to the employee.

For cost tracking, the function reads token counts directly from Gemini's response metadata. Tokens are how AI services charge: more tokens means higher cost. The function extracts three counts (input tokens for the question, output tokens for the answer, total tokens) and returns them in a dict. These exact numbers flow to LangSmith, which calculates the dollar cost of each answer. Making up or estimating these numbers would give false cost reports, so they must always come from the response.

The function also measures duration (how long the call took, including retries), which helps track the desk's responsiveness.

Three guardrails protect the system: the API key stays in `.env` and is never logged or printed; the `@traceable` decorator stays unchanged so LangSmith gets the right metadata; and no new dependencies are added, keeping the environment stable.

The implementation is simple: create a Gemini client, call `generate_content()` with retry logic from the tenacity library, extract the response text and metadata, return a dict. The tests verify this works with a fake Gemini (no key needed) and also include a live test for the real API.
