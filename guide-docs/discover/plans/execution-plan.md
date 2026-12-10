# Execution Plan for Module 3b

## Files to Change (in order)

### 1. `guard.py`
Implement the `refusal_for(text, asker_id)` function:
- Use regex `r'\b[Ee]\d{3}\b'` to find all staff IDs in the text
- Compare each found ID (case-insensitive) with the asker_id
- Return None if no IDs found or only asker's own ID
- Return `{"title": "...", "reason": "..."}` if another employee's ID is found

### 2. `agent.py`
Implement the `answer(session, text, asker_id)` function as a LangGraph StateGraph:
- Define state schema with TypedDict: conversation, ai_calls, steps, tool_results, tokens, reply
- Create model_step node: calls call_model(), adds ai_step, updates conversation and tokens
- Create tool_step node: calls each tool via call_tool(), catches exceptions, adds tool_step and tool_results
- Create routing edge: checks if ai_calls >= MAX_AI_CALLS or no tool_calls, routes to END or back to model
- Compile the graph with model_step as entry point
- Run the graph with initial state
- Return the final state formatted as required dict

## Tests to Run

After implementation, run these tests in order:
1. `uv run pytest tests/test_module3b.py -v` - all 8 tests must pass
2. `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - should mention EXP-0033
4. `uv run ask.py "Show me E012's claims" --as E017` - should refuse with no AI/tool calls
5. `uv run check.py` - all checks must pass

## What Will NOT Be Done

Following the module scope:
- No conversation memory across messages
- No asking clarifying questions back to the user  
- No YAML allow-list configuration
- No changes to any given files (mcp_runtime.py, model_tools.py, handler.py, test_module3b.py)
- No additional test files (unless extra tests are desired, but not required)
