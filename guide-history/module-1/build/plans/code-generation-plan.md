# Code Generation Plan: Module 1 - The Gemini Call

## Implementation Steps

### File: `gemini_client.py`

- [x] **Step 1:** Add the `@retry` decorator above the existing `@traceable` decorator on `call_gemini()`. Use `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4), reraise=True)`. This makes tenacity retry up to 3 times with exponential backoff before giving up.

- [x] **Step 2:** Remove the `raise NotImplementedError(...)` line from the function body.

- [x] **Step 3:** Add timing logic at the start of the function: `start_time = time.time()`. This captures the start time before any API calls or retries.

- [x] **Step 4:** Create the Gemini client inside the function: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`. This reads the key from the environment and creates an authenticated client.

- [x] **Step 5:** Make the API call with proper error handling:
  - Wrap the call in try-except to catch all exceptions after retries
  - Call: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
  - On exception after all retries exhausted: log the error and raise `GeminiAPIError("Gemini API failed after 3 attempts")`

- [x] **Step 6:** Extract the reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`. This handles cases where response might have no text.

- [x] **Step 7:** Extract and map the token counts from the response:
  - Read `response.usage_metadata.prompt_token_count`, `response.usage_metadata.candidates_token_count`, `response.usage_metadata.total_token_count`
  - Create dict: `usage_metadata = {"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`

- [x] **Step 8:** Calculate duration and return the result dict:
  - Calculate: `duration = time.time() - start_time`
  - Return: `{"reply": reply, "usage_metadata": usage_metadata, "duration": duration}`

## Verification After Implementation

After completing all steps, verify:
1. The `@retry` decorator is above `@traceable`
2. The retry parameters match the specification exactly
3. The API call uses the exact method signature from the requirements
4. Token counts are mapped with the correct key names (`input_tokens`, not `prompt_token_count`)
5. Duration includes retry time (measured from start to end)
6. `GeminiAPIError` is raised after retry exhaustion with a simple message
7. No API key is logged or printed anywhere
8. The `@traceable` decorator line is unchanged
