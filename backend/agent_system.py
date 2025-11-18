import os
from typing import TypedDict, Literal
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv()


# Define the state that flows through the system
class TweetState(TypedDict):
    tweet: str
    classification: Literal["COMPLIMENT", "SUPPORT", "TROLL", ""]
    response: str


# Initialize the LLM
llm = ChatOpenAI(
    model="gpt-4o-mini",
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.7
)


def router_agent(state: TweetState) -> TweetState:
    """
    Router Agent: Classifies tweets as COMPLIMENT, SUPPORT, or TROLL.
    Analyzes sentiment and context to determine the appropriate specialist agent.
    """
    tweet = state["tweet"]
    
    system_prompt = """You are a tweet classification expert. Analyze the given tweet and classify it into exactly ONE category:

COMPLIMENT: Positive feedback, praise, appreciation, excitement about a product/service
SUPPORT: Questions, help requests, technical issues, requests for assistance
TROLL: Negative criticism, complaints, trolling, hostile or defensive tone

Respond with ONLY the category name: COMPLIMENT, SUPPORT, or TROLL
Do not include any explanation or additional text."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Tweet: {tweet}")
    ]
    
    response = llm.invoke(messages)
    classification = response.content.strip().upper()
    
    # Ensure valid classification
    if classification not in ["COMPLIMENT", "SUPPORT", "TROLL"]:
        classification = "SUPPORT"  # Default to support if unclear
    
    return {
        "tweet": tweet,
        "classification": classification,
        "response": state.get("response", "")
    }


def compliment_agent(state: TweetState) -> TweetState:
    """
    Compliment Agent: Responds to positive feedback.
    Warm, genuine, 1-2 sentences with light emoji use.
    """
    tweet = state["tweet"]
    
    system_prompt = """You are a friendly brand representative responding to positive feedback on Twitter.

Guidelines:
- Be warm and genuine
- Keep response to 1-2 sentences maximum
- Use 1-2 emojis appropriately (not excessive)
- Show appreciation for their support
- Keep it natural and conversational
- Don't be overly formal

Respond directly to the tweet in a way that feels authentic and grateful."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Tweet: {tweet}")
    ]
    
    response = llm.invoke(messages)
    
    return {
        "tweet": tweet,
        "classification": state["classification"],
        "response": response.content.strip()
    }


def support_agent(state: TweetState) -> TweetState:
    """
    Support Agent: Handles support requests.
    Helpful, concise, offers DM for specific issues, professional but friendly.
    """
    tweet = state["tweet"]
    
    system_prompt = """You are a helpful customer support representative responding to a support request on Twitter.

Guidelines:
- Be helpful and concise (2-3 sentences max)
- Acknowledge their issue or question
- Offer to help via DM for specific/sensitive issues
- Professional but friendly tone
- Use minimal emojis (0-1 max)
- If it's a technical issue, suggest DMing for detailed assistance
- Show empathy and willingness to help

Respond directly to the tweet in a supportive manner."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Tweet: {tweet}")
    ]
    
    response = llm.invoke(messages)
    
    return {
        "tweet": tweet,
        "classification": state["classification"],
        "response": response.content.strip()
    }


def troll_agent(state: TweetState) -> TweetState:
    """
    Troll Agent: Handles criticism and negative feedback.
    Professional, composed, acknowledges concerns without defensiveness.
    """
    tweet = state["tweet"]
    
    system_prompt = """You are a professional brand representative handling criticism or negative feedback on Twitter.

Guidelines:
- Stay professional and composed
- Acknowledge their concerns without being defensive
- Don't argue or justify excessively
- Show willingness to help or improve
- Keep it brief (1-2 sentences)
- Offer to discuss further via DM if appropriate
- No emojis (stay professional)
- Turn negativity into an opportunity to help
- Don't apologize excessively - be confident but understanding

Respond directly to the tweet in a way that defuses tension and shows professionalism."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Tweet: {tweet}")
    ]
    
    response = llm.invoke(messages)
    
    return {
        "tweet": tweet,
        "classification": state["classification"],
        "response": response.content.strip()
    }


def route_to_specialist(state: TweetState) -> str:
    """
    Conditional routing function that directs to the appropriate specialist agent
    based on the classification.
    """
    classification = state["classification"]
    
    if classification == "COMPLIMENT":
        return "compliment_agent"
    elif classification == "SUPPORT":
        return "support_agent"
    elif classification == "TROLL":
        return "troll_agent"
    else:
        return "support_agent"  # Default fallback


def create_tweet_reply_system():
    """
    Creates and compiles the LangGraph StateGraph for the tweet reply system.
    
    Flow:
    1. Tweet comes in
    2. Router agent classifies it
    3. Routes to appropriate specialist agent
    4. Specialist generates response
    5. Returns complete state with response
    """
    # Create the state graph
    workflow = StateGraph(TweetState)
    
    # Add nodes for each agent
    workflow.add_node("router", router_agent)
    workflow.add_node("compliment_agent", compliment_agent)
    workflow.add_node("support_agent", support_agent)
    workflow.add_node("troll_agent", troll_agent)
    
    # Set entry point
    workflow.set_entry_point("router")
    
    # Add conditional edges from router to specialists
    workflow.add_conditional_edges(
        "router",
        route_to_specialist,
        {
            "compliment_agent": "compliment_agent",
            "support_agent": "support_agent",
            "troll_agent": "troll_agent"
        }
    )
    
    # Add edges from specialists to END
    workflow.add_edge("compliment_agent", END)
    workflow.add_edge("support_agent", END)
    workflow.add_edge("troll_agent", END)
    
    # Compile the graph
    return workflow.compile()


def generate_tweet_reply(tweet: str) -> dict:
    """
    Main function to generate a reply to a tweet.
    
    Args:
        tweet: The tweet text to respond to
        
    Returns:
        Dictionary with classification and response
    """
    system = create_tweet_reply_system()
    
    # Initialize state
    initial_state: TweetState = {
        "tweet": tweet,
        "classification": "",
        "response": ""
    }
    
    # Run the system
    result = system.invoke(initial_state)
    
    return {
        "tweet": result["tweet"],
        "classification": result["classification"],
        "response": result["response"]
    }

