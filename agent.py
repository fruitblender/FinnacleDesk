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


class State(TypedDict):
    """The agent's state tracked through the graph."""
    conversation: list[types.Content]
    ai_calls: int
    reply: str
    steps: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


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
    # Store session and asker_id in closure so nested functions can access them
    tools_cache = None
    
    async def model_step(state: State) -> State:
        """Call the AI model with the conversation and available tools."""
        nonlocal tools_cache
        
        # Get tools once (they don't change during one message)
        if tools_cache is None:
            tools_cache = await list_tools(session)
        
        # Call the model
        result = await call_model(state["conversation"], tools_cache)
        
        # Append the model's Content to conversation
        state["conversation"].append(result["content"])
        
        # Increment AI call counter
        state["ai_calls"] += 1
        
        # Add tokens to running totals
        state["input_tokens"] += result["usage_metadata"]["input_tokens"]
        state["output_tokens"] += result["usage_metadata"]["output_tokens"]
        state["total_tokens"] += result["usage_metadata"]["total_tokens"]
        
        # Store the reply text
        state["reply"] = result["text"]
        
        # Append an ai_step to steps
        state["steps"].append(ai_step(state["ai_calls"], result))
        
        return state
    
    async def tools_step(state: State) -> State:
        """Call the tools the model requested."""
        # Get the last message (the model's reply with tool calls)
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the parts
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        # Call each tool and collect results
        calls_and_results = []
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                
                # Add to tool_results list
                state["tool_results"].append({"name": call.name, "data": result})
                
                # Append a tool_step to steps
                state["steps"].append(make_tool_step(call.name, result, time.time() - start))
            except Exception as e:
                calls_and_results.append((call, e))
                state["steps"].append(make_tool_step(call.name, e, time.time() - start))
        
        # Create the tool reply message and append to conversation
        tool_message = tool_reply(calls_and_results)
        state["conversation"].append(tool_message)
        
        return state
    
    def should_continue(state: State) -> str:
        """Route: continue to tools if the model asked for them, otherwise end."""
        # Get the last Content from conversation
        last_content = state["conversation"][-1]
        
        # Check if it has any tool calls
        has_tool_calls = any(part.function_call for part in last_content.parts)
        
        # Continue if tools requested AND we haven't hit the limit
        if has_tool_calls and state["ai_calls"] < MAX_AI_CALLS:
            return "tools_step"
        else:
            return END
    
    # Create initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "reply": "",
        "steps": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
    }
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_step)
    graph.add_node("tools_step", tools_step)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tools_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return as a plain dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
