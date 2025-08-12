import os
from dotenv import load_dotenv
from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver

# Load environment variables from a .env file
# Make sure you create a .env file with your OPENAI_API_KEY
load_dotenv()

# --- 1. Define the Tool ---
# An agent needs tools to interact with the world.
# We'll create a simple "fact_check" tool.

@tool
def fact_check_tool(topic: str):
    """
    A tool to perform a fact-check on a given topic.
    In a real application, this would call a search API or a database.
    """
    print(f"---TOOL CALLED: Fact-checking '{topic}'---")
    # This is a mock response for demonstration.
    return f"According to my sources, the information about '{topic}' is confirmed to be accurate."

tools = [fact_check_tool]

# --- 2. Define the Agent State ---
# This is the "whiteboard" for our agent. We use MessagesState for conversations.
class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], lambda x, y: x + y]

# --- 3. Define the Nodes ---
# These are the "workers" in our graph.

# Set up the LLM and bind the tools to it
llm = ChatOpenAI(model="gpt-4o-mini")
llm_with_tools = llm.bind_tools(tools)

def agent_node(state: AgentState):
    """
    The main "brain" of the agent. It calls the LLM to decide the next action.
    """
    print("---AGENT NODE: Thinking...---")
    response = llm_with_tools.invoke(state['messages'])
    return {"messages": [response]}

# The ToolNode is a pre-built node that executes the tools called by the LLM.
tools_node = ToolNode(tools)

# --- 4. Define the Router ---
# This function decides the next step after the agent node runs.
def router(state: AgentState) -> str:
    """
    Checks the last message from the agent.
    If it contains tool calls, it routes to the 'tools' node.
    Otherwise, it ends the conversation for that turn.
    """
    print("---ROUTER: Deciding next step---")
    last_message = state['messages'][-1]
    if last_message.tool_calls:
        print("Decision: Call a tool.")
        return "tools"
    else:
        print("Decision: Respond directly.")
        return END

# --- 5. Construct the Graph ---
workflow = StateGraph(AgentState)

workflow.add_node("agent", agent_node)
workflow.add_node("tools", tools_node)

workflow.set_entry_point("agent")

# Add the conditional router
workflow.add_conditional_edges("agent", router)

# Add a normal edge to loop back from the tools to the agent
# This creates the "reason-act" loop.
workflow.add_edge("tools", "agent")

# --- 6. Add Memory and Compile ---
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

# --- 7. Create the Interactive Loop ---
if __name__ == "__main__":
    print("AI Fact-Checker Assistant is online. Type 'quit' to exit.")
    
    # Each conversation needs a unique ID.
    config = {"configurable": {"thread_id": "fact-checker-thread-1"}}

    while True:
        user_input = input("You: ")
        if user_input.lower() == 'quit':
            print("Assistant signing off. Goodbye!")
            break

        # Create the input for the graph
        inputs = {"messages": [HumanMessage(content=user_input)]}
        
        # Stream the response so we can see the output at each step
        for event in app.stream(inputs, config, stream_mode="values"):
            # The pretty_print() method is a convenient way to display messages
            event['messages'][-1].pretty_print()

