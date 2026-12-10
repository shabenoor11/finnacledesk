# Requirements for Module 3b: The Guard and The Agent

## Goal
Implement a security guard that blocks questions about other employees' data before any AI call, and implement an AI agent loop that lets the model choose tools, calls them, and returns an answer within a strict 4-call limit.

## Functional Requirements

### FR1: Guard blocks other employee IDs
The `guard.refusal_for(text, asker_id)` function searches the message text for staff IDs in the pattern E### (case-insensitive, like E012 or e012). If any staff ID other than the asker's own ID is found, the function returns a dict with `title` and `reason` fields explaining the refusal. If no staff IDs are found, or only the asker's own ID appears, it returns None to allow the message through.

**How tested:** Test with messages containing E012, e012, E013 as different employee (E017 asking). Verify refusal is returned. Test with E017's own ID or no ID - verify None is returned. Check that refused messages show no AI calls or tool calls in steps.

### FR2: Agent runs a model-tool loop
The `agent.answer(session, text, asker_id)` function implements a LangGraph StateGraph with two nodes: a model step that calls the AI and a tool step that executes requested tools. The model step calls `model_tools.call_model()` with the conversation and available tools, adds the response to conversation, records an ai_step, and updates token counts. The tool step calls each requested tool via `model_tools.call_tool()`, catches any exceptions, records tool_step and tool_results, and adds a tool_reply to the conversation.

**How tested:** Run the agent with a message that needs tools. Verify it calls the model, then the tool, then the model again. Check that the reply contains the expected information (FIN-001 for handbook queries, EXP-0033 for claims). Verify steps are in order: ai, tool, ai.

### FR3: Agent stops after 4 AI calls maximum
The routing edge checks the ai_calls count after each model step. If ai_calls >= 4 (MAX_AI_CALLS), or if the model's response contains no tool_calls, the graph ends. Otherwise, it routes back to the model step after executing tools. The ai_calls counter increments only in the model step, never in an edge.

**How tested:** Use a fake model that always requests tools (never answers). Verify the agent stops after exactly 4 AI calls, not more. Check that ai_calls in the result equals 4.

### FR4: Agent returns structured results
The function returns a dict with: `reply` (the model's final text, or "" if stopped at limit), `steps` (list of ai_step and tool_step dicts in execution order), `ai_calls` (total count), `input_tokens`, `output_tokens`, `total_tokens` (summed across all AI calls), and `tool_results` (list of dicts with tool name and data).

**How tested:** Check that the returned dict has all required keys. Verify token counts sum correctly (200 input + 40 output = 240 total for 2 AI calls in test). Verify steps list matches execution order.

## Guardrails

### G1: Staff ID pattern enforcement in code
The guard uses a regular expression `r'\b[Ee]\d{3}\b'` to find staff IDs. The pattern matches word boundaries to avoid false matches in words like "E-mail" or "123". This pattern cannot be bypassed by prompt engineering.

**How enforced:** Regex pattern is hardcoded in guard.py. The guard runs before `agent.answer()` is called, so refused messages never reach the AI model.

### G2: Maximum AI call limit in code
The MAX_AI_CALLS constant is set to 4. The routing edge condition `state["ai_calls"] >= MAX_AI_CALLS` is checked after each model step. This prevents runaway loops where a confused model keeps requesting tools.

**How enforced:** The check happens in the edge function, which is code the model cannot influence. The ai_calls counter is in state and only increments in the model step (a node).

### G3: State changes only in nodes
LangGraph only persists state changes made inside nodes (steps), not in edges. All state modifications (adding to conversation, incrementing ai_calls, appending to steps, updating tokens) happen only inside the model_step and tool_step functions, never in the routing edge.

**How enforced:** Code review and testing. If state were changed in an edge, the reply would be empty (as noted in the test: "Is state being changed in an edge? LangGraph ignores that").

## What This Module Does NOT Include
- Conversation memory across multiple messages (each message starts fresh)
- Asking the user clarifying questions
- A YAML allow-list of approved questions
- Multi-turn refinement or confirmation

These features are in the full production build shown by the facilitator, not in this learning module.
