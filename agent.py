"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 8 ✓: Define the State TypedDict
class State(TypedDict):
    conversation: list[types.Content]
    ai_calls: int
    steps: list[dict]
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str
    tools: list[dict]
    session: ClientSession
    asker_id: str
    last_tool_calls: list  # Store tool calls from model for routing


# Step 9 ✓: Create model_step function
async def model_node(state: State) -> State:
    """Call the model and update state with its response."""
    result = await call_model(state["conversation"], state["tools"])
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Append model's content to conversation
    state["conversation"].append(result["content"])
    
    # Add AI step to steps list
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Update token counts
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    # If model returned text without tool calls, set reply
    if result["text"] and not result["tool_calls"]:
        state["reply"] = result["text"]
    
    # Store tool calls for routing decision
    state["last_tool_calls"] = result["tool_calls"]
    
    return state


# Step 10 ✓: Create tool_step function
async def tool_node(state: State) -> State:
    """Execute the requested tools and update state with results."""
    tool_calls = state["last_tool_calls"]
    calls_and_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            # Call the tool with asker_id in meta
            result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            # Record successful result
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            # Store exception as result
            result = e
        
        elapsed = round(time.time() - start, 2)
        
        # Add tool step to steps list
        state["steps"].append(make_tool_step(call.name, result, elapsed))
        
        # Collect for tool_reply
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


# Step 11 ✓: Create routing function
def should_continue(state: State) -> str:
    """Determine whether to continue calling tools or end."""
    # Check if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Check if model didn't request any tools (or we have a reply)
    if not state["last_tool_calls"] or state["reply"]:
        return "end"
    
    return "continue"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Step 12 ✓: Get available tools
    tools = await list_tools(session)
    
    # Step 13 ✓: Create initial state
    initial_state = State(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        ai_calls=0,
        steps=[],
        tool_results=[],
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        reply="",
        tools=tools,
        session=session,
        asker_id=asker_id,
        last_tool_calls=[]
    )
    
    # Step 14 ✓: Build the StateGraph
    workflow = StateGraph(State)
    workflow.add_node("model", model_node)
    workflow.add_node("tools", tool_node)
    workflow.set_entry_point("model")
    workflow.add_conditional_edges("model", should_continue, {"continue": "tools", "end": END})
    workflow.add_edge("tools", "model")
    
    # Step 15 ✓: Compile the graph
    app = workflow.compile()
    
    # Step 16 ✓: Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Step 17 ✓: Return formatted result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"]
    }
