# Execution Plan: Module 1 - The Gemini Call

## Files to Change

### 1. `gemini_client.py` - Fill in `call_gemini()` function body
**Current state:** Function raises `NotImplementedError`  
**Changes needed:**
- Add retry decorator to the function using tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- Create a Gemini client using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Record start time before the API call
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- Extract the reply text from `response.text` (or empty string if none)
- Extract token counts from `response.usage_metadata` and map to the required dict format
- Calculate duration from start time to end time
- Return dict with `reply`, `usage_metadata`, and `duration`
- Wrap the entire logic in try-except to catch all exceptions after retries and raise `GeminiAPIError`

**Why this file:** This is the only application code file that needs changes per the module requirements.

## Files That Will Not Change

- `handler.py` - Already handles the `call_gemini()` response correctly
- `main.py` - Server routes are complete
- `ask.py` - CLI tool is complete  
- `check.py` - Validation checks are complete
- `ui/` - Chat interface is complete
- `tests/test_module1.py` - Locked test file, cannot change
- `pyproject.toml` - Dependencies are already correct
- `.env` - Key is already there (we just read it)

## Tests to Run

### 1. Unit tests - `uv run pytest tests/test_module1.py`
**What it verifies:**
- Function returns the reply text
- Token counts are read from response (not made up)
- Question and system instruction are sent correctly
- Duration is reported
- Failures trigger retries
- After 3 failures, raises GeminiAPIError
- (Live test skipped unless `RUN_LIVE=1`)

### 2. CLI test - `uv run ask.py "What is FinnacleDesk?" --as E012`
**What it verifies:**
- Real Gemini API call works end-to-end
- Reply text is returned
- Token counts appear in the usage section
- The full flow through handler.py works

### 3. Full validation - `uv run check.py`
**What it verifies:**
- All environment settings present
- Chat page loads (GET /)
- Employees endpoint works (GET /api/employees)
- Chat endpoint works (POST /api/chat)
- Gemini API responds
- LangSmith tracing configured
- Handler function returns a reply

## What We Will Not Do

**No new dependencies:** The required libraries (genai, tenacity, langsmith) are already in `pyproject.toml`.

**No changes to the retry configuration:** We'll use exactly `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` as specified.

**No additional error handling logic:** The retry decorator handles all exceptions the same way, which is sufficient for this module.

**No logging configuration changes:** The logger is already set up; we'll just use it for retry messages.

**No optimization or caching:** Module 1 focuses on reliability and accuracy, not performance.

**No additional features:** We won't add conversation history, streaming responses, or other features mentioned in later modules.

## Implementation Order

1. **Add the retry decorator** - Apply `@retry` above the existing `@traceable` decorator
2. **Set up timing** - Record `start_time = time.time()` at the beginning
3. **Create the Gemini client** - `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
4. **Make the API call** - Call `generate_content()` with the specified parameters
5. **Extract the response** - Get text, map token counts to dict format
6. **Calculate duration** - `time.time() - start_time`
7. **Return the result** - Dict with reply, usage_metadata, duration
8. **Handle exhausted retries** - Catch exceptions and raise `GeminiAPIError`

This is **one unit of work:** filling in one function body. All changes go in a single implementation turn.
