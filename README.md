# Tweet Reply Bot - Multi-Agent System

An intelligent tweet reply system using LangGraph's multi-agent architecture. The system automatically classifies tweets and generates contextually appropriate responses using specialized AI agents.

## Project Structure

```
.
├── backend/          # FastAPI backend
│   ├── main.py      # Main application file with /reply endpoint
│   ├── agent_system.py  # Multi-agent LangGraph system (Router + 3 Specialists)
│   ├── agent.py     # Simple conversational agent (legacy)
│   └── Pipfile      # Python dependencies (FastAPI, LangGraph, LangChain)
├── frontend/         # React frontend
│   ├── src/         # Source files
│   ├── package.json # Node dependencies
│   └── vite.config.js
├── env.example      # Environment variables template
├── start.sh         # Script to run both servers
└── README.md
```

## Prerequisites

- Python 3.11+
- Node.js 18+
- pipenv (`pip install pipenv`)

## Setup

1. **Clone and navigate to the project:**
   ```bash
   cd tweet-reply-bot
   ```

2. **Set up environment variables:**
   ```bash
   cp env.example .env
   ```
   
   Then edit `.env` and add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-openai-api-key-here
   ```

3. **Install Backend Dependencies:**
   ```bash
   cd backend
   pipenv install
   cd ..
   ```
   
   This will install:
   - FastAPI - Web framework
   - Uvicorn - ASGI server
   - LangGraph - Agent orchestration framework
   - LangChain - LLM framework
   - LangChain-OpenAI - OpenAI integration

4. **Install Frontend Dependencies:**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

## Running the Application

### Option 1: Run both servers with one command
```bash
chmod +x start.sh
./start.sh
```

### Option 2: Run servers separately

**Terminal 1 - Backend:**
```bash
cd backend
pipenv run uvicorn main:app --reload
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## Accessing the Application

- **Frontend:** http://localhost:5173
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

## API Endpoints

- `GET /` - Hello World endpoint
- `GET /health` - Health check endpoint
- `POST /reply` - **Multi-agent tweet reply system**
  - Request body: `{ "tweet": "your tweet text" }`
  - Response: `{ "tweet": "...", "classification": "COMPLIMENT|SUPPORT|TROLL", "response": "..." }`
- `POST /chat` - Simple conversational agent (legacy)
  - Request body: `{ "message": "your message here" }`
  - Response: `{ "response": "agent's response" }`

## Multi-Agent Architecture

The system uses **LangGraph StateGraph** to orchestrate multiple specialized agents:

### 🎯 Router Agent
- **Purpose**: Classifies incoming tweets
- **Classifications**: 
  - **COMPLIMENT** 💚 - Positive feedback, praise, appreciation
  - **SUPPORT** 🛟 - Questions, help requests, technical issues
  - **TROLL** 🛡️ - Criticism, complaints, hostile feedback
- **Logic**: Analyzes sentiment and context using GPT-4o-mini

### 💚 Compliment Agent
- **Style**: Warm and genuine
- **Format**: 1-2 sentences with light emoji use
- **Goal**: Show appreciation for positive feedback

### 🛟 Support Agent
- **Style**: Helpful and concise
- **Format**: 2-3 sentences, professional but friendly
- **Features**: Offers DM for specific issues, minimal emojis

### 🛡️ Troll Agent
- **Style**: Professional and composed
- **Format**: 1-2 sentences, no emojis
- **Goal**: Acknowledge concerns without defensiveness, offer help

### Flow Diagram
```
Tweet Input
    ↓
Router Agent (Classify)
    ↓
    ├─→ COMPLIMENT → Compliment Agent → Response
    ├─→ SUPPORT → Support Agent → Response
    └─→ TROLL → Troll Agent → Response
```

## Features

- 🤖 **Multi-agent system** powered by LangGraph
- 🎯 **Intelligent classification** of tweet sentiment
- 💬 **Contextual responses** from specialized agents
- 🎨 **Modern UI** with color-coded classifications
- 🔄 **Real-time processing** with loading states
- 🚀 **One-command startup** script

## Technologies Used

### Backend
- FastAPI - Modern Python web framework
- Uvicorn - ASGI server
- LangGraph - Agent orchestration and state management
- LangChain - LLM framework
- LangChain-OpenAI - OpenAI API integration
- python-dotenv - Environment variable management

### Frontend
- React 18 - UI library
- Vite - Build tool and dev server
- Modern CSS with animations and gradients

## How It Works

### State Management
The system uses LangGraph's `StateGraph` to manage tweet processing:

```python
class TweetState(TypedDict):
    tweet: str           # Original tweet
    classification: str  # COMPLIMENT, SUPPORT, or TROLL
    response: str        # Generated reply
```

### Processing Flow
1. **Tweet Input**: User submits a tweet via the React frontend
2. **Router Agent**: Analyzes and classifies the tweet using OpenAI
3. **Conditional Routing**: LangGraph routes to the appropriate specialist
4. **Response Generation**: Specialist agent crafts a contextual reply
5. **Return Results**: Classification and response sent back to frontend

### Example Usage

**Input Tweet**: "Your product is amazing! Best purchase I've made this year! 🎉"
- **Classification**: COMPLIMENT 💚
- **Response**: "Thank you so much! We're thrilled you're loving it! 💙 Your support means the world to us!"

**Input Tweet**: "How do I reset my password? I can't log in."
- **Classification**: SUPPORT 🛟
- **Response**: "We can help you with that! Please DM us your account email and we'll send you a password reset link right away."

**Input Tweet**: "This service is terrible. Worst experience ever."
- **Classification**: TROLL 🛡️
- **Response**: "We're sorry to hear about your experience. We'd like to make this right - please DM us with details so we can help resolve this."

## Extending the System

Want to add more agent types? Here's how:

1. **Add new classification** in `TweetState` type
2. **Update router agent** prompt with new category
3. **Create specialist agent** function with your custom logic
4. **Add node to graph** in `create_tweet_reply_system()`
5. **Update conditional routing** in `route_to_specialist()`
6. **Update frontend UI** for new classification color/emoji

