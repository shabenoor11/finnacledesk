# G.U.I.D.E. Audit Trail

## Module 3b Start, 2026-12-10T14:14:53Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read all given files (mcp_runtime.py, model_tools.py, handler.py, test_module3b.py, guard.py, agent.py). Identified that I need to implement two functions: guard.refusal_for() to check for other employee IDs in the message, and agent.answer() as a LangGraph StateGraph with model and tool steps. The agent must stop after 4 AI calls and return steps in order.
**Decision:** Proceeding to Requirements stage — writing questions file first.

## Requirements, 2026-12-10T14:32:22Z
**Student said:** "done now start the srever"
**Done:** Wrote requirements.md with 4 functional requirements (FR1: guard blocks other employee IDs with regex pattern, FR2: agent runs model-tool loop with LangGraph, FR3: agent stops after 4 AI calls max, FR4: agent returns structured results with reply/steps/tokens) and 3 guardrails (staff ID pattern in code, max call limit in code, state changes only in nodes). All answers were A (recommended options).
**Decision:** Requirements approved. Proceeding to Execution Plan stage.

## Execution Plan, 2026-12-10T14:34:42Z
**Student said:** "next"
**Done:** Wrote execution-plan.md listing the two files to change (guard.py with refusal_for function, agent.py with LangGraph StateGraph), the tests to run, and what won't be done (no conversation memory, no questions back, no allow-list).
**Decision:** Execution plan approved. Proceeding to Code Generation Plan stage.

## Code Generation Plan, 2026-12-10T14:35:55Z
**Student said:** "yes"
**Done:** Wrote code-generation-plan.md with 22 steps: Part 1 implements guard.py with regex pattern for staff IDs (steps 1-6), Part 2 implements agent.py with LangGraph StateGraph including State TypedDict, model_step, tool_step, routing function, graph building and execution (steps 7-17), Part 3 runs all tests (steps 18-22).
**Decision:** Code generation plan approved. Starting implementation now.

## Code and Test Run, 2026-12-10T15:01:44Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 3b: the guard and the agent\"."
**Done:** Implemented guard.py with regex pattern `\b[Ee]\d{3}\b` to find and refuse other employee IDs (steps 1-6 complete). Implemented agent.py with async model_node and tool_node functions, LangGraph StateGraph with routing, proper state management only in nodes, exception handling in tool calls (steps 7-17 complete). Ran pytest: all 12 tests passed in 35.81s. Verified guard refusal works with no AI/tool calls. All code generation plan steps complete (steps 18-22).
**Decision:** All tests pass. Ready to stage and commit.
