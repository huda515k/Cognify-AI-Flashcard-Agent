#!/bin/bash
# run_cognify.sh
echo "Starting Cognify Wrapper Agent..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Load .env file if it exists
if [ -f ".env" ]; then
    export $(cat .env | grep -v '^#' | xargs)
    echo "✓ Loaded environment variables from .env"
fi

# Check for API key if using Gemini
if [ -z "$LLM_PROVIDER" ] || [ "$LLM_PROVIDER" = "gemini" ]; then
    if [ -z "$GOOGLE_API_KEY" ]; then
        echo ""
        echo "⚠️  WARNING: GOOGLE_API_KEY is not set!"
        echo "   The agent will run in mock mode (rule-based recommendations)."
        echo ""
        echo "   To enable full LLM features:"
        echo "   1. Get API key from: https://makersuite.google.com/app/apikey"
        echo "   2. Create .env file: cp .env.example .env"
        echo "   3. Add your key to .env: GOOGLE_API_KEY=your_key_here"
        echo "   4. Or export: export GOOGLE_API_KEY=your_key_here"
        echo ""
        echo "   Alternatively, use Ollama (local):"
        echo "   export LLM_PROVIDER=ollama"
        echo "   (Make sure Ollama is running: ollama serve)"
        echo ""
    else
        echo "✓ Google API key found - LLM features enabled"
    fi
fi

# Install dependencies if needed
pip install -q -r requirements.txt

uvicorn agents.cognify_wrapper.app:app --host 0.0.0.0 --port 5020 --reload


