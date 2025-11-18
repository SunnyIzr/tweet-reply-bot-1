from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
from agent import get_response
from agent_system import generate_tweet_reply

load_dotenv()

app = FastAPI()

# CORS middleware to allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    response: str


class TweetRequest(BaseModel):
    tweet: str


class TweetResponse(BaseModel):
    tweet: str
    classification: str
    response: str


@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat endpoint that accepts a message and returns a response from the agent.
    """
    response = get_response(request.message)
    return ChatResponse(response=response)


@app.post("/reply", response_model=TweetResponse)
async def reply(request: TweetRequest):
    """
    Tweet reply endpoint that uses multi-agent system to generate contextual replies.
    
    Flow:
    1. Router agent classifies the tweet (COMPLIMENT, SUPPORT, or TROLL)
    2. Routes to appropriate specialist agent
    3. Specialist generates tailored response
    4. Returns classification and response
    """
    result = generate_tweet_reply(request.tweet)
    return TweetResponse(**result)

