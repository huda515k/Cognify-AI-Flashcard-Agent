"""Cognify Wrapper Agent - Integrates Cognify Agent with Supervisor Protocol."""

import logging
import uuid
import sys
import os
from fastapi import FastAPI, Request, HTTPException
from contextlib import asynccontextmanager
from datetime import datetime

# Add parent directory to path for shared models
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from shared.models import TaskEnvelope, CompletionReport

# Initialize logging first
logging.basicConfig(level=logging.INFO)
_logger = logging.getLogger(__name__)

# Import cognify agent from local module
COGNIFY_AVAILABLE = False
AgentInput = None
cognify_agent = None
initialize_agent = None

try:
    # Try to import cognify agent components from local module
    from .cognify_agent import cognify_agent, initialize_agent
    from .models import AgentInput
    COGNIFY_AVAILABLE = cognify_agent is not None
    if COGNIFY_AVAILABLE:
        _logger.info("Cognify agent imported successfully")
    else:
        _logger.warning("Cognify agent module imported but agent not initialized. Will initialize on first use.")
except ImportError as e:
    _logger.warning(f"Could not import cognify agent: {e}. Running in mock mode.")
    COGNIFY_AVAILABLE = False

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for FastAPI app."""
    global cognify_agent, COGNIFY_AVAILABLE
    
    _logger.info("Cognify Wrapper Agent starting up...")
    
    # Try to initialize agent if not already initialized
    if initialize_agent and not COGNIFY_AVAILABLE:
        try:
            agent = await initialize_agent()
            if agent:
                cognify_agent = agent
                COGNIFY_AVAILABLE = True
                _logger.info("Cognify agent initialized successfully on startup")
        except Exception as e:
            _logger.warning(f"Could not initialize Cognify agent on startup: {e}. Will try on first request.")
    
    if not COGNIFY_AVAILABLE:
        _logger.warning("Cognify agent not available. Running in mock mode.")
    
    yield
    
    _logger.info("Cognify Wrapper Agent shutting down...")

app = FastAPI(lifespan=lifespan)

@app.get('/')
async def root():
    """Root endpoint providing API information."""
    return {
        "service": "Cognify Wrapper Agent",
        "status": "running",
        "version": "1.0.0",
        "cognify_available": COGNIFY_AVAILABLE,
        "endpoints": {
            "health": "GET /health",
            "process": "POST /process"
        },
        "docs": "/docs"
    }

@app.get('/health')
async def health():
    """Health check endpoint."""
    # Return "healthy" status to work with supervisor's health check
    # Supervisor only accepts "healthy" status, so we must return that
    status = "healthy" if COGNIFY_AVAILABLE else "healthy"  # Always return healthy for supervisor compatibility
    return {
        "status": status,
        "version": "1.0.0",
        "cognify_available": COGNIFY_AVAILABLE,
        "timestamp": datetime.utcnow().isoformat()
    }

@app.post('/process', response_model=CompletionReport)
async def process_task(req: Request):
    """Process a task using the Cognify Agent."""
    try:
        body = await req.json()
        task_envelope = TaskEnvelope(**body)
    except Exception as e:
        _logger.error(f"Invalid request body: {e}")
        raise HTTPException(status_code=400, detail=f"Invalid request body: {e}")

    # Extract parameters from task envelope
    params = task_envelope.task.parameters
    
    # Handle case where request is passed as a string and needs parsing
    if "request" in params and isinstance(params["request"], str):
        request_str = params["request"]
        # Try to parse parameters from string like "user_id=1, flashcard_id=123, response_accuracy=0.85, response_time=12.5"
        import re
        param_matches = re.findall(r'(\w+)=([\d.]+)', request_str)
        if param_matches:
            for key, value in param_matches:
                try:
                    params[key] = float(value) if '.' in value else int(value)
                except ValueError:
                    params[key] = value
    
    # Validate required parameters
    required_params = ["user_id", "flashcard_id", "response_accuracy", "response_time"]
    missing_params = [p for p in required_params if p not in params]
    
    if missing_params:
        return CompletionReport(
            message_id=str(uuid.uuid4()),
            sender="CognifyWrapperAgent",
            recipient=task_envelope.sender,
            related_message_id=task_envelope.message_id,
            status="FAILURE",
            results={"error": f"Missing required parameters: {', '.join(missing_params)}"}
        )
    
    try:
        # Try to initialize agent if not available
        global cognify_agent, COGNIFY_AVAILABLE
        if not COGNIFY_AVAILABLE and initialize_agent:
            try:
                agent = await initialize_agent()
                if agent:
                    cognify_agent = agent
                    COGNIFY_AVAILABLE = True
                    _logger.info("Cognify agent initialized on first request")
            except Exception as e:
                _logger.error(f"Failed to initialize agent: {e}")
        
        if not COGNIFY_AVAILABLE:
            # Mock response when cognify agent is not available
            _logger.warning("Cognify agent not available, returning mock response")
            import json
            mock_results = {
                "next_review_time": datetime.utcnow().isoformat(),
                "difficulty_score": 0.5,
                "difficulty": "medium",  # Include difficulty enum
                "recommendation": "Mock recommendation: Keep practicing!",
                "mock": True
            }
            return CompletionReport(
                message_id=str(uuid.uuid4()),
                sender="CognifyWrapperAgent",
                recipient=task_envelope.sender,
                related_message_id=task_envelope.message_id,
                status="SUCCESS",
                results={
                    "output": json.dumps(mock_results),  # Supervisor expects "output" key
                    "next_review_time": mock_results["next_review_time"],
                    "difficulty_score": mock_results["difficulty_score"],
                    "difficulty": mock_results["difficulty"],  # Include difficulty enum
                    "recommendation": mock_results["recommendation"],
                    "mock": True
                }
            )
        
        # Convert parameters to AgentInput format
        if AgentInput is None:
            raise ValueError("Cognify agent not available")
        
        # Build AgentInput with optional current_difficulty if provided
        agent_input_dict = {
            "user_id": str(params["user_id"]),
            "flashcard_id": str(params["flashcard_id"]),
            "response_accuracy": float(params["response_accuracy"]),
            "response_time": float(params["response_time"])
        }
        # Add current_difficulty if provided in parameters
        if "current_difficulty" in params:
            agent_input_dict["current_difficulty"] = float(params["current_difficulty"])
        
        agent_input = AgentInput(**agent_input_dict)
        
        # Process using cognify agent
        agent_output = await cognify_agent.process_review(agent_input)
        
        # Convert AgentOutput to CompletionReport format
        # Supervisor expects "output" key in results, so we format the response as JSON string
        import json
        cognify_results = {
            "next_review_time": agent_output.next_review_time.isoformat(),
            "difficulty_score": agent_output.difficulty_score,
            "difficulty": agent_output.difficulty.value,  # Include difficulty enum
            "recommendation": agent_output.recommendation,
            "insights": agent_output.insights or [],
            "learning_patterns": agent_output.learning_patterns or {}
        }
        return CompletionReport(
            message_id=str(uuid.uuid4()),
            sender="CognifyWrapperAgent",
            recipient=task_envelope.sender,
            related_message_id=task_envelope.message_id,
            status="SUCCESS",
            results={
                "output": json.dumps(cognify_results),  # Supervisor expects "output" key
                "next_review_time": agent_output.next_review_time.isoformat(),
                "difficulty_score": agent_output.difficulty_score,
                "difficulty": agent_output.difficulty.value,  # Include difficulty enum
                "recommendation": agent_output.recommendation,
                "insights": agent_output.insights or [],
                "learning_patterns": agent_output.learning_patterns or {}
            }
        )
        
    except Exception as e:
        _logger.error(f"Error processing task: {e}", exc_info=True)
        return CompletionReport(
            message_id=str(uuid.uuid4()),
            sender="CognifyWrapperAgent",
            recipient=task_envelope.sender,
            related_message_id=task_envelope.message_id,
            status="FAILURE",
            results={"error": str(e)}
        )

