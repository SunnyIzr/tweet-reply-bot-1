import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()


class State(TypedDict):
    messages: Annotated[list, add_messages]


def create_agent():
    """Create a simple LangGraph conversational agent."""
    
    # Initialize the LLM
    llm = ChatOpenAI(
        model="gpt-4o-mini",
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Define the chatbot node
    def chatbot(state: State):
        """Simple chatbot that echoes back the user's message."""
        user_message = state["messages"][-1].content
        # For now, just echo back what the user said
        response = f"You said: {user_message}"
        return {"messages": [{"role": "assistant", "content": response}]}
    
    # Build the graph
    graph_builder = StateGraph(State)
    graph_builder.add_node("chatbot", chatbot)
    graph_builder.set_entry_point("chatbot")
    graph_builder.add_edge("chatbot", END)
    
    graph = graph_builder.compile()
    return graph


def get_response(message: str) -> str:
    """
    Get a response from the agent for a given message.
    
    Args:
        message: The user's input message
        
    Returns:
        The agent's response
    """
    agent = create_agent()
    
    # Invoke the agent with the user's message
    result = agent.invoke({
        "messages": [{"role": "user", "content": message}]
    })
    
    # Extract the assistant's response
    return result["messages"][-1].content

