# Cognify - AI-Powered Adaptive Learning Assistant

An intelligent flashcard-based learning system that uses AI, dual memory systems, and adaptive algorithms to optimize learning through spaced repetition and personalized recommendations.

## 🎯 Overview

Cognify is a sophisticated adaptive learning assistant that combines:
- **AI-Powered Analysis**: Uses LLMs (Gemini/Ollama) for intelligent performance analysis
- **Dual Memory Systems**: Short-term memory for recent context, long-term memory for persistent learning patterns
- **Adaptive Algorithms**: Spaced repetition and difficulty adjustment based on performance
- **Modern Frontend**: React-based UI with state persistence and real-time updates

## ✨ Key Features

### 🧠 Dual Memory Architecture

#### Short-Term Memory (STM)
- **In-memory storage** for recent interactions (default: 50 per user)
- **Real-time pattern analysis** (performance trends, difficulty trends)
- **Conversation context** for LLM continuity
- **User pattern tracking** (avg accuracy, response time, trends)

#### Long-Term Memory (LTM)
- **SQLite database** for persistent storage
- **User learning profiles** (learning style, preferences, performance history)
- **Flashcard history** (review count, accuracy progression, difficulty evolution)
- **Learning pattern discovery** (consistent high performers, struggling students)
- **Semantic caching** (reduces LLM API calls)

### 🤖 AI Integration

Supports multiple LLM providers:

1. **Google Gemini** (Default)
   - Cloud-based AI analysis
   - Advanced performance insights
   - Personalized recommendations

2. **Ollama** (Local/On-premise)
   - Run locally for privacy
   - No API costs
   - Full control over models

3. **Dual Mode**
   - Gemini CLI for advanced features
   - Ollama for standard tasks
   - Optimal performance and cost

### 🔄 LangGraph Workflow

7-node intelligent processing pipeline:

1. **load_memory** - Loads STM and LTM context
2. **analyze_performance** - Calculates metrics with historical context
3. **llm_analysis** - AI-powered performance analysis
4. **update_schedule** - Adaptive spaced repetition scheduling
5. **generate_recommendation** - Personalized learning recommendations
6. **discover_patterns** - Identifies and saves learning patterns
7. **save_memory** - Persists to both memory systems

### 📚 Adaptive Learning

- **Spaced Repetition**: Performance-based review scheduling
- **Difficulty Adjustment**: Automatic difficulty tuning based on performance
- **Pattern Recognition**: Discovers learning patterns automatically
- **Performance Tracking**: Comprehensive analytics and insights

### 🎨 Modern Frontend

- **React + TypeScript**: Type-safe, modern UI
- **Material-UI**: Beautiful, responsive design
- **State Persistence**: localStorage for seamless navigation
- **Real-time Updates**: Live progress tracking
- **Interactive Study Sessions**: Engaging flashcard reviews

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+ (for frontend)
- SQLite (included with Python)

### Backend Setup

1. **Clone and navigate**:
   ```bash
   cd agents/cognify_wrapper
   ```

2. **Install dependencies**:
   ```bash
   pip install -r ../../requirements.txt
   ```

3. **Configure environment**:
   ```bash
   cp ../../.env.example ../../.env
   # Edit .env and add your API keys
   ```

4. **Run the agent**:
   ```bash
   cd ../..
   ./run_cognify.sh
   ```

The Cognify agent will be available at `http://localhost:5020`

### Frontend Setup

1. **Navigate to frontend**:
   ```bash
   cd "SPM Project-Cognify/frontend"
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm start
   ```

The frontend will be available at `http://localhost:3000`

## ⚙️ Configuration

### Environment Variables

```bash
# LLM Provider (gemini, ollama, or dual)
LLM_PROVIDER=gemini

# Gemini Configuration
GOOGLE_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-pro

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Memory Configuration
STM_SIZE=50
LTM_DB_PATH=cognify_ltm.db

# Agent Configuration
AGENT_TEMPERATURE=0.7
MAX_TOKENS=2000
```

## 📊 API Usage

### Review a Flashcard

```bash
curl -X POST http://localhost:5020/api/flashcards/123/review \
  -H "Content-Type: application/json" \
  -d '{
    "flashcard_id": "123",
    "response_accuracy": 0.85,
    "response_time": 12.5
  }'
```

### Response

```json
{
  "next_review_time": "2025-12-12T10:00:00",
  "difficulty_score": 0.65,
  "difficulty": "medium",
  "recommendation": "Great progress! Your accuracy is improving...",
  "insights": [
    "Your accuracy is improving compared to your average!",
    "You're responding faster - great progress!"
  ],
  "learning_patterns": {
    "consistent_high_performer": {
      "confidence": 0.9,
      "description": "User consistently performs well"
    }
  }
}
```

## 🏗️ Architecture

```
┌─────────────────────────────────────┐
│      Cognify Agent (LangGraph)      │
├─────────────────────────────────────┤
│  • LLM Integration (Gemini/Ollama) │
│  • Short-Term Memory (STM)          │
│  • Long-Term Memory (LTM)          │
│  • Pattern Discovery                │
│  • Semantic Caching                 │
└─────────────────────────────────────┘
           │              │
           ▼              ▼
    ┌──────────┐   ┌──────────┐
    │   STM    │   │   LTM    │
    │ (Memory) │   │ (SQLite) │
    └──────────┘   └──────────┘
```

## 📁 Project Structure

```
agents/cognify_wrapper/
├── app.py                 # FastAPI application
├── cognify_agent.py       # Main agent with LangGraph workflow
├── memory.py              # STM and LTM implementations
├── config.py              # Configuration management
├── models.py              # Data models
├── gemini_cli_integration.py  # Gemini CLI wrapper
└── ollama_integration.py  # Ollama integration

SPM Project-Cognify/
├── app/                   # Backend API
│   ├── agents/           # Cognify agent integration
│   ├── routers/          # API routes
│   └── services/         # Business logic
└── frontend/             # React frontend
    ├── src/
    │   ├── pages/        # Page components
    │   ├── components/   # Reusable components
    │   └── contexts/     # React contexts
```

## 🔍 How Memory Works

### Short-Term Memory (STM)
- Stores last 50 interactions per user
- Calculates real-time patterns (trends, averages)
- Maintains conversation context for LLM
- Fast, in-memory access

### Long-Term Memory (LTM)
- Persistent SQLite database
- User profiles and learning history
- Flashcard review history
- Discovered learning patterns
- Semantic cache for LLM responses

### Memory Flow
1. **Request arrives** → Load STM (recent) + LTM (history)
2. **Process** → Use both memories for context
3. **Analyze** → LLM uses full context for insights
4. **Save** → Update both STM and LTM
5. **Return** → Personalized recommendation

## 🧪 Testing

### Run Tests
```bash
pytest agents/cognify_wrapper/
```

### Integration Test
```bash
# Start services first
./run_cognify.sh

# Run integration test
python tests/integration_test.py
```

## 📝 Features in Detail

### Adaptive Difficulty
- Automatically adjusts based on performance
- Considers historical accuracy
- Smooth transitions between difficulty levels

### Spaced Repetition
- Performance-based scheduling
- Optimal review intervals
- Adapts to learning speed

### Pattern Discovery
- Identifies consistent patterns
- Tracks performance trends
- Provides actionable insights

### Semantic Caching
- Caches LLM responses
- Reduces API costs
- Faster response times

## 🤝 Integration

Cognify can be integrated with:
- **Supervisor Systems**: Multi-agent orchestration
- **Custom Frontends**: RESTful API
- **Learning Platforms**: Standard HTTP endpoints

## 📄 License

This project is part of a multi-agent system for adaptive learning.

## 🙏 Acknowledgments

Built with:
- LangChain & LangGraph
- FastAPI
- React & Material-UI
- SQLite
