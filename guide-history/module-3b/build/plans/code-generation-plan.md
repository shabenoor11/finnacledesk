# Code Generation Plan for Module 3b

## Part 1: Implement guard.py

- [x] **Step 1:** Import the `re` module for regular expressions at the top of guard.py

- [x] **Step 2:** In `refusal_for(text, asker_id)`, define the regex pattern `r'\b[Ee]\d{3}\b'` to match staff IDs (E followed by 3 digits, case-insensitive, with word boundaries)

- [x] **Step 3:** Use `re.findall()` to find all staff IDs in the text

- [x] **Step 4:** Loop through found IDs and compare each one (case-insensitive) with the asker_id

- [x] **Step 5:** If a different ID is found, return a dict with appropriate title and reason explaining the security policy

- [x] **Step 6:** If no other IDs found (loop completes), return None to allow the message through

## Part 2: Implement agent.py

- [x] **Step 7:** Import required modules: `import time`, `from typing import TypedDict`, `from langgraph.graph import StateGraph, END`, and import functions from model_tools

- [x] **Step 8:** Define the State TypedDict class with fields: conversation (list), ai_calls (int), steps (list), tool_results (list), input_tokens (int), output_tokens (int), total_tokens (int), reply (str), tools (list), session (ClientSession), asker_id (str)

- [x] **Step 9:** Create `model_step(state: State) -> State` function that:
  - Calls `call_model(state["conversation"], state["tools"])`
  - Increments state["ai_calls"] by 1
  - Appends the model's content to state["conversation"]
  - Appends `ai_step(state["ai_calls"], result)` to state["steps"]
  - Adds tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
  - If result has text and no tool_calls, sets state["reply"] to the text
  - Stores result["tool_calls"] in state for routing (or stores in a new field)
  - Returns the updated state

- [x] **Step 10:** Create `tool_step(state: State) -> State` function that:
  - Gets the tool_calls from the previous model result (stored in state)
  - Creates an empty list for calls_and_results
  - For each tool_call, records start time, calls `call_tool(state["session"], call.name, call.args, state["asker_id"])` inside try/except
  - If successful, appends {"name": call.name, "data": result} to state["tool_results"]
  - If exception, stores the exception object as result
  - Appends tool_step(call.name, result, elapsed_time) to state["steps"]
  - Appends (call, result) to calls_and_results
  - Calls `tool_reply(calls_and_results)` and appends the result to state["conversation"]
  - Returns the updated state

- [x] **Step 11:** Create `should_continue(state: State) -> str` routing function that:
  - Checks if state["ai_calls"] >= MAX_AI_CALLS, returns "end"
  - Checks if the last model call had no tool_calls (or state["reply"] is not empty), returns "end"
  - Otherwise returns "continue"

- [x] **Step 12:** In the `answer()` function, call `await list_tools(session)` to get available tools

- [x] **Step 13:** Create initial state dict with conversation starting with user's message, ai_calls=0, empty lists for steps and tool_results, all token counts at 0, empty reply, the tools list, the session, and asker_id

- [x] **Step 14:** Build the StateGraph:
  - Create `workflow = StateGraph(State)`
  - Add model_step node: `workflow.add_node("model", model_step)`
  - Add tool_step node: `workflow.add_node("tools", tool_step)`
  - Set entry point: `workflow.set_entry_point("model")`
  - Add conditional edge from model: `workflow.add_conditional_edges("model", should_continue, {"continue": "tools", "end": END})`
  - Add edge from tools back to model: `workflow.add_edge("tools", "model")`

- [x] **Step 15:** Compile the graph: `app = workflow.compile()`

- [x] **Step 16:** Run the graph with the initial state: `final_state = await app.ainvoke(initial_state)`

- [x] **Step 17:** Return the formatted result dict with reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, and tool_results from final_state

## Part 3: Testing

- [x] **Step 18:** Run `uv run pytest tests/test_module3b.py -v` and verify all 8 tests pass

- [x] **Step 19:** Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001

- [x] **Step 20:** Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033

- [x] **Step 21:** Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls

- [x] **Step 22:** Run `uv run check.py` and verify all checks pass
