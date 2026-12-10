# Requirement Verification Questions for Module 3b

Before writing the requirements, I need to clarify a few edge cases and design choices:

## Q1: How should the guard handle staff IDs with varying formats?
The task mentions E012 and e012 (case-insensitive). Should the guard:

A. Match exactly the pattern E followed by 3 digits, case-insensitive (E012, e012) *(recommended)*  
B. Also handle variations like E12 (without leading zero)  
C. Also handle E followed by any number of digits  
D. Other (please describe)

**Reason for A:** The test examples show E012 and e012, and the data files use the E### format consistently. This is the simplest and most precise pattern.

[Answer]:A

## Q2: If multiple staff IDs appear in one message, how should the guard handle it?
For example: "Compare E012's claims with E017's claims"

A. Refuse if ANY staff ID other than the asker's appears *(recommended)*  
B. Refuse only if ALL staff IDs are different from the asker's  
C. Allow if the asker's ID is mentioned anywhere  
D. Other (please describe)

**Reason for A:** The security requirement is strict: "an employee must never see someone else's claims, however the question is worded." Any mention of another ID should be refused.

[Answer]:A

## Q3: What should happen if the model asks for a tool that doesn't exist?
A. Catch the error and return it to the model in tool_reply(), let the model recover *(recommended)*  
B. Stop the agent and return an error message  
C. Skip the tool call and continue  
D. Other (please describe)

**Reason for A:** The model might hallucinate a tool name. Returning the error lets the model try again or apologize, using up one of its 4 AI calls.

[Answer]:A

## Q4: How should the agent handle when the model stops generating before reaching MAX_AI_CALLS?
A. Return the reply immediately when the model gives text without requesting tools *(recommended)*  
B. Always use all 4 AI calls  
C. Ask the model to confirm its answer  
D. Other (please describe)

**Reason for A:** If the model answers the question, we should return that answer. The 4-call limit is a ceiling, not a target.

[Answer]:A

## Q5: Should the agent handle the case where call_tool() raises an exception?
A. Catch exceptions, record them in tool_results as errors, and pass them to the model via tool_reply() *(recommended)*  
B. Let the exception bubble up to handler.py  
C. Skip failed tools and don't tell the model  
D. Other (please describe)

**Reason for A:** The test file shows tool_step() can handle exceptions (it checks `isinstance(result, Exception)`). This lets the model know what failed and potentially recover.

[Answer]:A

## Q6: What should the state schema include for the LangGraph agent?
A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), tokens (dict), reply (str) *(recommended)*  
B. Only conversation and reply  
C. Only conversation, reply, and ai_calls  
D. Other (please describe)

**Reason for A:** The return value needs ai_calls, steps, tool_results, reply, and token counts. These must be accumulated across multiple turns, so they belong in state.

[Answer]:A

## Assumptions I'm making:
1. The staff ID pattern is exactly one letter 'E' followed by exactly 3 digits (E012, e012).
2. The guard should do a case-insensitive search for staff IDs.
3. The agent should use `model_tools.list_tools(session)` to get available tools at the start.
4. The conversation starts with the user's message as `types.Content(role="user", parts=[types.Part(text=text)])`.
5. After each AI call that requests tools, we add the AI's response content to the conversation, then add the tool_reply() content.
6. The routing edge should check both `ai_calls >= MAX_AI_CALLS` and whether tool_calls is empty.
