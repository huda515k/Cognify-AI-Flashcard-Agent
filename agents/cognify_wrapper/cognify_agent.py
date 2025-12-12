"""Cognify Agent - Full-Fledged AI Agent with Memory and LLM Integration."""

import os
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, TypedDict, Optional
import numpy as np
from langgraph.graph import StateGraph, END
from langchain.schema import HumanMessage, SystemMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI

# Initialize logger first
_logger = logging.getLogger(__name__)

# Ollama integration - try langchain-ollama first, fallback to direct integration
OLLAMA_AVAILABLE = False
ChatOllama = None

try:
    from langchain_ollama import ChatOllama
    OLLAMA_AVAILABLE = True
    _logger.info("Using langchain-ollama for Ollama integration")
except (ImportError, Exception) as e:
    # Fallback to direct integration
    try:
        from .ollama_integration import DirectOllamaLLM
        ChatOllama = DirectOllamaLLM  # Use as drop-in replacement
        OLLAMA_AVAILABLE = True
        _logger.info("Using direct Ollama integration (langchain-ollama not available)")
    except Exception as e2:
        OLLAMA_AVAILABLE = False
        _logger.warning(f"Ollama integration not available: {e2}")

from .models import AgentInput, AgentOutput, DifficultyLevel
from .config import settings
from .memory import ShortTermMemory, LongTermMemory, Interaction
from .gemini_cli_integration import GeminiCLIWrapper

_logger = logging.getLogger(__name__)


class AgentState(TypedDict):
    """Enhanced state for the Cognify Agent with memory context."""
    user_id: str
    flashcard_id: str
    response_accuracy: float
    response_time: float
    current_difficulty: float
    review_count: int
    correct_count: int
    next_review_time: datetime
    difficulty_score: float
    recommendation: str
    insights: List[str]
    performance_analysis: Dict[str, Any]
    learning_patterns: Dict[str, Any]
    memory_context: Dict[str, Any]
    llm_analysis: Optional[str]
    deep_ai_analysis: Optional[Dict[str, Any]]


class CognifyAgent:
    """Advanced AI-Centric Learning Assistant with Dual LLM Architecture."""
    
    def __init__(self):
        """Initialize the Cognify Agent with dual LLM and memory systems."""
        # Initialize dual LLM architecture
        self.gemini_cli = None
        self.ollama_llm = None
        self.gemini_llm = None
        
        self._initialize_dual_llm()
        
        # Memory systems
        self.stm = ShortTermMemory(max_size=settings.stm_size)
        self.ltm = LongTermMemory(db_path=settings.ltm_db_path)
        
        # Build workflow
        self.graph = self._build_graph()
        
        _logger.info(f"Initialized Advanced CognifyAgent with {settings.llm_provider} mode")
        _logger.info(f"  - Gemini CLI: {'✓' if self.gemini_cli and self.gemini_cli.available else '✗'}")
        _logger.info(f"  - Ollama: {'✓' if self.ollama_llm else '✗'}")
        _logger.info(f"  - Gemini API: {'✓' if self.gemini_llm else '✗'}")
    
    def _initialize_dual_llm(self):
        """Initialize dual LLM architecture: Gemini CLI for advanced, Ollama for standard tasks."""
        # Initialize Gemini CLI for advanced features (better quota)
        if settings.use_gemini_cli and settings.google_api_key:
            try:
                self.gemini_cli = GeminiCLIWrapper(api_key=settings.google_api_key)
                _logger.info("Gemini CLI initialized for advanced AI features")
            except Exception as e:
                _logger.warning(f"Gemini CLI initialization failed: {e}")
                self.gemini_cli = None
        
        # Initialize Ollama for standard tasks (fast, local)
        if settings.llm_provider in ["dual", "ollama"]:
            if OLLAMA_AVAILABLE and ChatOllama:
                try:
                    # Check if it's DirectOllamaLLM (has different init signature)
                    if hasattr(ChatOllama, '__name__') and 'DirectOllama' in ChatOllama.__name__:
                        self.ollama_llm = ChatOllama(
                            model=settings.ollama_model,
                            base_url=settings.ollama_base_url,
                            temperature=settings.temperature
                        )
                    else:
                        # langchain-ollama ChatOllama
                        self.ollama_llm = ChatOllama(
                            model=settings.ollama_model,
                            base_url=settings.ollama_base_url,
                            temperature=settings.temperature,
                            num_ctx=4096
                        )
                    _logger.info(f"Ollama initialized with model: {settings.ollama_model}")
                except Exception as e:
                    _logger.warning(f"Ollama initialization failed: {e}")
                    self.ollama_llm = None
            else:
                _logger.warning("Ollama not available")
        
        # Initialize Gemini API as fallback/primary
        if settings.llm_provider in ["dual", "gemini"]:
            if settings.google_api_key:
                try:
                    self.gemini_llm = ChatGoogleGenerativeAI(
                        model=settings.gemini_model,
                        google_api_key=settings.google_api_key,
                        temperature=settings.temperature
                    )
                    _logger.info(f"Gemini API initialized with model: {settings.gemini_model}")
                except Exception as e:
                    _logger.warning(f"Gemini API initialization failed: {e}")
                    self.gemini_llm = None
            else:
                _logger.warning("Gemini API key not set")
        
        # Ensure at least one LLM is available
        if not self.gemini_cli and not self.ollama_llm and not self.gemini_llm:
            raise ValueError("No LLM available! Please configure at least one provider.")
    
    def _get_llm_for_task(self, task_type: str = "standard"):
        """Get appropriate LLM for task type.
        
        Args:
            task_type: "advanced" (use Gemini CLI), "standard" (use Ollama), "fallback" (use Gemini API)
        """
        if task_type == "advanced" and self.gemini_cli and self.gemini_cli.available:
            return "gemini_cli"
        elif task_type == "standard" and self.ollama_llm:
            return "ollama"
        elif self.gemini_llm:
            return "gemini"
        elif self.ollama_llm:
            return "ollama"
        elif self.gemini_cli and self.gemini_cli.available:
            return "gemini_cli"
        else:
            return None
    
    def _build_graph(self) -> StateGraph:
        """Build the enhanced LangGraph workflow with intelligent nodes."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("load_memory", self.load_memory)
        workflow.add_node("analyze_performance", self.analyze_performance)
        workflow.add_node("llm_analysis", self.llm_analysis)
        workflow.add_node("update_schedule", self.update_schedule)
        workflow.add_node("generate_recommendation", self.generate_recommendation)
        workflow.add_node("discover_patterns", self.discover_patterns)
        workflow.add_node("save_memory", self.save_memory)
        
        # Add edges - enhanced workflow
        workflow.set_entry_point("load_memory")
        workflow.add_edge("load_memory", "analyze_performance")
        workflow.add_edge("analyze_performance", "llm_analysis")
        workflow.add_edge("llm_analysis", "update_schedule")
        workflow.add_edge("update_schedule", "generate_recommendation")
        workflow.add_edge("generate_recommendation", "discover_patterns")
        workflow.add_edge("discover_patterns", "save_memory")
        workflow.add_edge("save_memory", END)
        
        return workflow.compile()
    
    async def load_memory(self, state: AgentState) -> AgentState:
        """Load relevant memory context (STM and LTM)."""
        user_id = state["user_id"]
        flashcard_id = state["flashcard_id"]
        
        # Load short-term memory
        recent_interactions = self.stm.get_recent_interactions(user_id, limit=10)
        user_patterns = self.stm.get_user_patterns(user_id)
        conversation_context = self.stm.get_conversation_context(user_id, limit=5)
        
        # Load long-term memory
        await self.ltm.initialize()
        user_profile = await self.ltm.get_user_profile(user_id)
        flashcard_history = await self.ltm.get_flashcard_history(user_id, flashcard_id)
        learning_patterns = await self.ltm.get_learning_patterns(user_id)
        
        # Build memory context
        state["memory_context"] = {
            "recent_interactions_count": len(recent_interactions),
            "user_patterns": user_patterns,
            "conversation_context": conversation_context,
            "user_profile": user_profile,
            "flashcard_history": flashcard_history,
            "learning_patterns": learning_patterns,
            "review_count": flashcard_history["review_count"] if flashcard_history else 0,
            "correct_count": flashcard_history["correct_count"] if flashcard_history else 0
        }
        
        # Update state with historical data
        if flashcard_history:
            state["review_count"] = flashcard_history["review_count"]
            state["correct_count"] = flashcard_history["correct_count"]
            if not state.get("current_difficulty"):
                # Use last difficulty from history if available
                progression = flashcard_history.get("difficulty_progression", [])
                if progression:
                    state["current_difficulty"] = progression[-1].get("score", 0.5)
        
        _logger.debug(f"Loaded memory context for user {user_id}, flashcard {flashcard_id}")
        return state
    
    def analyze_performance(self, state: AgentState) -> AgentState:
        """Analyze user performance with enhanced metrics."""
        accuracy = state["response_accuracy"]
        response_time = state["response_time"]
        current_difficulty = state.get("current_difficulty", 0.5)
        memory_context = state["memory_context"]
        
        # Calculate performance metrics
        time_score = self._calculate_time_score(response_time)
        accuracy_score = accuracy
        
        # Weighted performance score with context
        performance_score = (accuracy_score * 0.7) + (time_score * 0.3)
        
        # Adaptive difficulty adjustment based on history
        history = memory_context.get("flashcard_history")
        if history:
            avg_accuracy = history.get("avg_accuracy", accuracy)
            # Consider historical performance
            if performance_score >= 0.8 and avg_accuracy >= 0.75:
                new_difficulty = min(current_difficulty + 0.15, 1.0)
            elif performance_score <= 0.4 or (history.get("review_count", 0) > 3 and avg_accuracy < 0.5):
                new_difficulty = max(current_difficulty - 0.15, 0.0)
            else:
                new_difficulty = current_difficulty + (0.1 if performance_score > 0.6 else -0.05)
                new_difficulty = max(0.0, min(1.0, new_difficulty))
        else:
            # First review - standard adjustment
            if performance_score >= 0.8:
                new_difficulty = min(current_difficulty + 0.1, 1.0)
            elif performance_score <= 0.4:
                new_difficulty = max(current_difficulty - 0.1, 0.0)
            else:
                new_difficulty = current_difficulty
        
        state["difficulty_score"] = new_difficulty
        
        # Enhanced performance analysis
        state["performance_analysis"] = {
            "performance_score": performance_score,
            "time_score": time_score,
            "accuracy_score": accuracy_score,
            "difficulty_change": new_difficulty - current_difficulty,
            "relative_to_history": {
                "vs_avg_accuracy": accuracy - (history.get("avg_accuracy", accuracy) if history else accuracy),
                "vs_avg_time": response_time - (history.get("avg_response_time", response_time) if history else response_time)
            },
            "trend": memory_context.get("user_patterns", {}).get("performance_trend", "unknown")
        }
        
        return state
    
    async def llm_analysis(self, state: AgentState) -> AgentState:
        """Advanced AI-powered performance analysis using dual LLM architecture."""
        performance = state["performance_analysis"]
        memory_context = state["memory_context"]
        user_id = state["user_id"]
        flashcard_id = state["flashcard_id"]
        
        # Use Gemini CLI for deep AI analysis (better quota, advanced capabilities)
        if self.gemini_cli and self.gemini_cli.available:
            try:
                # Prepare data for Gemini CLI
                user_history = [
                    {
                        "accuracy": i.performance_metrics.get("response_accuracy", 0),
                        "time": i.performance_metrics.get("response_time", 0),
                        "timestamp": i.timestamp.isoformat()
                    }
                    for i in self.stm.get_recent_interactions(user_id, limit=10)
                ]
                
                performance_data = {
                    "current": {
                        "accuracy": state['response_accuracy'],
                        "response_time": state['response_time'],
                        "performance_score": performance['performance_score'],
                        "difficulty_change": performance['difficulty_change']
                    },
                    "historical": {
                        "review_count": state['review_count'],
                        "correct_count": state['correct_count'],
                        "avg_accuracy": memory_context.get('flashcard_history', {}).get('avg_accuracy', 0),
                        "trend": performance.get('trend', 'unknown')
                    }
                }
                
                # Deep AI analysis using Gemini CLI
                deep_analysis = await self.gemini_cli.deep_performance_analysis(
                    current_session=performance_data["current"],
                    historical_data=performance_data["historical"],
                    user_profile=memory_context.get('user_profile', {})
                )
                
                if "error" not in deep_analysis:
                    analysis = deep_analysis.get("analysis", str(deep_analysis))
                    state["llm_analysis"] = analysis
                    state["deep_ai_analysis"] = deep_analysis  # Store full analysis
                    _logger.info("Used Gemini CLI for deep AI analysis")
                else:
                    # Fallback to standard LLM
                    analysis = await self._standard_llm_analysis(state, performance, memory_context, user_id, flashcard_id)
                    state["llm_analysis"] = analysis
            except Exception as e:
                _logger.warning(f"Gemini CLI analysis failed: {e}, falling back to standard LLM")
                analysis = await self._standard_llm_analysis(state, performance, memory_context, user_id, flashcard_id)
                state["llm_analysis"] = analysis
        else:
            # Use standard LLM (Ollama or Gemini API)
            analysis = await self._standard_llm_analysis(state, performance, memory_context, user_id, flashcard_id)
            state["llm_analysis"] = analysis
        
        # Add to conversation context
        self.stm.add_conversation_context(user_id, "assistant", analysis)
        
        return state
    
    async def _standard_llm_analysis(
        self, 
        state: AgentState, 
        performance: Dict[str, Any],
        memory_context: Dict[str, Any],
        user_id: str,
        flashcard_id: str
    ) -> str:
        """Standard LLM analysis using Ollama or Gemini API."""
        context_prompt = f"""You are an advanced AI learning assistant analyzing a student's flashcard review performance.

Current Performance:
- Accuracy: {state['response_accuracy']:.2%}
- Response Time: {state['response_time']:.2f} seconds
- Performance Score: {performance['performance_score']:.2f}
- Difficulty Change: {performance['difficulty_change']:+.2f}

Historical Context:
- Total Reviews: {state['review_count']}
- Correct Answers: {state['correct_count']}
- Average Accuracy: {memory_context.get('flashcard_history', {}).get('avg_accuracy', 0):.2%} (if available)
- Performance Trend: {performance.get('trend', 'unknown')}

User Patterns:
{self._format_user_patterns(memory_context.get('user_patterns', {}))}

Provide a brief, insightful analysis of this performance. Focus on:
1. What this performance indicates about the student's understanding
2. Any concerning patterns or positive trends
3. Contextual insights based on their learning history

Keep it concise (2-3 sentences)."""

        # Check semantic cache
        cached_response = await self.ltm.semantic_cache_lookup(context_prompt)
        if cached_response:
            return cached_response
        
        # Get appropriate LLM
        llm_type = self._get_llm_for_task("standard")
        if not llm_type:
            return f"Performance analysis: Score {performance['performance_score']:.2f}, {'improving' if performance['difficulty_change'] > 0 else 'needs attention'}."
        
        try:
            messages = [
                SystemMessage(content="You are an expert educational AI assistant specializing in adaptive learning and performance analysis."),
                HumanMessage(content=context_prompt)
            ]
            
            if llm_type == "ollama" and self.ollama_llm:
                response = await self.ollama_llm.ainvoke(messages)
            elif llm_type == "gemini" and self.gemini_llm:
                response = await self.gemini_llm.ainvoke(messages)
            else:
                raise ValueError(f"LLM type {llm_type} not available")
            
            analysis = response.content if hasattr(response, 'content') else str(response)
            
            # Cache the response
            await self.ltm.semantic_cache_save(context_prompt, analysis, {
                "user_id": user_id,
                "flashcard_id": flashcard_id,
                "performance_score": performance['performance_score'],
                "llm_type": llm_type
            })
            
            return analysis
        except Exception as e:
            _logger.error(f"Standard LLM analysis failed: {e}")
            return f"Performance analysis: Score {performance['performance_score']:.2f}, {'improving' if performance['difficulty_change'] > 0 else 'needs attention'}."
    
    def update_schedule(self, state: AgentState) -> AgentState:
        """Update review schedule using advanced spaced repetition algorithm."""
        performance_score = state["performance_analysis"]["performance_score"]
        difficulty = state["difficulty_score"]
        review_count = state["review_count"]
        memory_context = state["memory_context"]
        
        # Enhanced spaced repetition algorithm (SM-2 inspired but adaptive)
        if performance_score >= 0.9:
            # Excellent performance - significant interval increase
            ease_factor = 2.5 + (difficulty * 0.3)
            interval = max(24, int(24 * ease_factor * (1 + review_count * 0.1)))  # hours
        elif performance_score >= 0.75:
            # Good performance - moderate increase
            ease_factor = 2.0 + (difficulty * 0.2)
            interval = max(12, int(24 * ease_factor))  # hours
        elif performance_score >= 0.6:
            # Moderate performance - maintain or slight increase
            interval = 24  # 24 hours
        elif performance_score >= 0.4:
            # Poor performance - shorter interval
            interval = max(6, int(12 / (1 + difficulty)))
        else:
            # Very poor performance - immediate review
            interval = max(1, int(6 / (2 + difficulty)))
        
        # Adjust based on user patterns
        user_patterns = memory_context.get("user_patterns", {})
        if user_patterns.get("performance_trend") == "declining":
            interval = int(interval * 0.8)  # Review sooner if declining
        elif user_patterns.get("performance_trend") == "improving":
            interval = int(interval * 1.1)  # Can wait slightly longer if improving
        
        state["next_review_time"] = datetime.now() + timedelta(hours=interval)
        
        return state
    
    async def generate_recommendation(self, state: AgentState) -> AgentState:
        """Generate personalized recommendations using Ollama (fast, local LLM)."""
        performance = state["performance_analysis"]
        accuracy = state["response_accuracy"]
        response_time = state["response_time"]
        llm_analysis = state.get("llm_analysis", "")
        memory_context = state["memory_context"]
        user_id = state["user_id"]
        
        # Use Ollama for recommendations (fast, local, no quota concerns)
        recommendation_prompt = f"""Based on the following analysis, provide a personalized, actionable learning recommendation for the student.

Performance Analysis:
{llm_analysis}

Current Metrics:
- Accuracy: {accuracy:.2%}
- Response Time: {response_time:.2f} seconds
- Difficulty Level: {state['difficulty_score']:.2f}
- Performance Score: {performance['performance_score']:.2f}

Learning History:
- Total Reviews: {state['review_count']}
- Success Rate: {(state['correct_count'] / max(1, state['review_count'])):.2%}

Provide a specific, encouraging recommendation (2-3 sentences) that:
1. Acknowledges their current performance
2. Offers concrete next steps
3. Is personalized to their learning pattern

Be encouraging but realistic. Focus on actionable advice."""

        # Check cache
        cached_recommendation = await self.ltm.semantic_cache_lookup(recommendation_prompt)
        
        if cached_recommendation:
            recommendation = cached_recommendation
        else:
            # Use Ollama for recommendations (standard task)
            llm_type = self._get_llm_for_task("standard")
            if llm_type:
                try:
                    messages = [
                        SystemMessage(content="You are a supportive educational AI assistant. Provide clear, actionable learning recommendations."),
                        HumanMessage(content=recommendation_prompt)
                    ]
                    
                    if llm_type == "ollama" and self.ollama_llm:
                        response = await self.ollama_llm.ainvoke(messages)
                        _logger.debug("Used Ollama for recommendation generation")
                    elif llm_type == "gemini" and self.gemini_llm:
                        response = await self.gemini_llm.ainvoke(messages)
                        _logger.debug("Used Gemini API for recommendation generation")
                    else:
                        raise ValueError(f"LLM type {llm_type} not available")
                    
                    recommendation = response.content if hasattr(response, 'content') else str(response)
                    
                    # Cache
                    await self.ltm.semantic_cache_save(recommendation_prompt, recommendation, {
                        "user_id": user_id,
                        "performance_score": performance['performance_score'],
                        "llm_type": llm_type
                    })
                except Exception as e:
                    _logger.error(f"LLM recommendation failed: {e}")
                    recommendation = self._fallback_recommendation(accuracy, response_time)
            else:
                recommendation = self._fallback_recommendation(accuracy, response_time)
        
        state["recommendation"] = recommendation
        
        # Generate insights
        insights = []
        if performance.get("relative_to_history", {}).get("vs_avg_accuracy", 0) > 0.1:
            insights.append("Your accuracy is improving compared to your average!")
        if response_time < memory_context.get("flashcard_history", {}).get("avg_response_time", response_time):
            insights.append("You're responding faster - great progress!")
        if performance["difficulty_change"] > 0.1:
            insights.append("Difficulty increased - you're ready for more challenging content.")
        
        state["insights"] = insights
        
        # Add to conversation
        self.stm.add_conversation_context(user_id, "assistant", recommendation)
        
        return state
    
    async def discover_patterns(self, state: AgentState) -> AgentState:
        """Discover and save learning patterns."""
        user_id = state["user_id"]
        performance = state["performance_analysis"]
        memory_context = state["memory_context"]
        
        patterns = {}
        
        # Pattern: Consistent high performance
        if state["review_count"] >= 5 and performance["performance_score"] >= 0.8:
            recent_interactions = self.stm.get_recent_interactions(user_id, limit=5)
            if all(i.performance_metrics.get("response_accuracy", 0) >= 0.75 for i in recent_interactions):
                patterns["consistent_high_performer"] = {
                    "confidence": 0.9,
                    "description": "User consistently performs well on this flashcard"
                }
                await self.ltm.save_learning_pattern(
                    user_id, "consistent_high_performer", 
                    patterns["consistent_high_performer"], 0.9
                )
        
        # Pattern: Struggling with concept
        if state["review_count"] >= 3 and performance["performance_score"] < 0.5:
            patterns["struggling"] = {
                "confidence": 0.8,
                "description": "User is struggling with this concept",
                "suggestions": ["Break down into smaller parts", "Review fundamentals", "More practice needed"]
            }
            await self.ltm.save_learning_pattern(
                user_id, "struggling", patterns["struggling"], 0.8
            )
        
        # Pattern: Time-based performance
        avg_time = memory_context.get("flashcard_history", {}).get("avg_response_time", state["response_time"])
        if state["response_time"] < avg_time * 0.7:
            patterns["faster_processing"] = {
                "confidence": 0.7,
                "description": "User is processing this concept faster"
            }
        
        state["learning_patterns"] = patterns
        
        return state
    
    async def save_memory(self, state: AgentState) -> AgentState:
        """Save interaction to memory systems."""
        user_id = state["user_id"]
        flashcard_id = state["flashcard_id"]
        
        # Save to short-term memory
        interaction = Interaction(
            user_id=user_id,
            flashcard_id=flashcard_id,
            timestamp=datetime.now(),
            input_data={
                "response_accuracy": state["response_accuracy"],
                "response_time": state["response_time"],
                "current_difficulty": state.get("current_difficulty", 0.5)
            },
            output_data={
                "difficulty_score": state["difficulty_score"],
                "next_review_time": state["next_review_time"].isoformat(),
                "recommendation": state["recommendation"]
            },
            performance_metrics={
                "response_accuracy": state["response_accuracy"],
                "response_time": state["response_time"],
                "performance_score": state["performance_analysis"]["performance_score"]
            },
            context=state.get("memory_context")
        )
        self.stm.add_interaction(interaction)
        
        # Save to long-term memory
        await self.ltm.update_flashcard_history(
            user_id,
            flashcard_id,
            state["response_accuracy"],
            state["response_time"],
            state["difficulty_score"]
        )
        
        # Update user profile if significant changes
        user_patterns = self.stm.get_user_patterns(user_id)
        if user_patterns:
            await self.ltm.update_user_profile(user_id, {
                "learning_style": user_patterns,
                "preferred_difficulty_range": (
                    user_patterns.get("current_difficulty_range", (0.0, 1.0))[0],
                    user_patterns.get("current_difficulty_range", (0.0, 1.0))[1]
                ),
                "performance_history": {
                    "avg_accuracy": user_patterns.get("avg_accuracy", 0),
                    "avg_response_time": user_patterns.get("avg_response_time", 0),
                    "trend": user_patterns.get("performance_trend", "stable")
                }
            })
        
        return state
    
    def _calculate_time_score(self, response_time: float) -> float:
        """Calculate time-based performance score."""
        # Optimal response time is between 5-15 seconds
        if 5 <= response_time <= 15:
            return 1.0
        elif response_time < 5:
            # Too fast might indicate guessing
            return max(0.5, 1.0 - (5 - response_time) * 0.1)
        else:
            # Too slow indicates difficulty
            return max(0.1, 1.0 - (response_time - 15) * 0.05)
    
    def _score_to_difficulty_level(self, difficulty_score: float) -> DifficultyLevel:
        """Convert difficulty_score (0.0-1.0) to DifficultyLevel enum."""
        if difficulty_score <= 0.33:
            return DifficultyLevel.EASY
        elif difficulty_score <= 0.66:
            return DifficultyLevel.MEDIUM
        else:
            return DifficultyLevel.HARD
    
    def _fallback_recommendation(self, accuracy: float, response_time: float) -> str:
        """Fallback rule-based recommendation."""
        if accuracy >= 0.9 and response_time < 5.0:
            return "Excellent! You've mastered this concept. Consider moving to more challenging material."
        elif accuracy >= 0.7:
            return "Good progress! Keep practicing to solidify your understanding."
        elif accuracy >= 0.5:
            return "You're making progress. Try breaking down the concept into smaller parts."
        else:
            return "This concept needs more attention. Consider reviewing the fundamentals and practicing more."
    
    def _format_user_patterns(self, patterns: Dict[str, Any]) -> str:
        """Format user patterns for LLM context."""
        if not patterns:
            return "No historical patterns available (new user or insufficient data)."
        
        return f"""- Average Accuracy: {patterns.get('avg_accuracy', 0):.2%}
- Average Response Time: {patterns.get('avg_response_time', 0):.2f}s
- Performance Trend: {patterns.get('performance_trend', 'unknown')}
- Difficulty Trend: {patterns.get('difficulty_trend', 'unknown')}
- Total Interactions: {patterns.get('total_interactions', 0)}"""
    
    async def process_review(self, input_data: AgentInput) -> AgentOutput:
        """Process a review session and return recommendations."""
        # Use provided current_difficulty or default to 0.5
        current_difficulty = input_data.current_difficulty if input_data.current_difficulty is not None else 0.5
        
        # Initialize state
        initial_state = AgentState(
            user_id=input_data.user_id,
            flashcard_id=input_data.flashcard_id,
            response_accuracy=input_data.response_accuracy,
            response_time=input_data.response_time,
            current_difficulty=current_difficulty,
            review_count=0,
            correct_count=0,
            next_review_time=datetime.now(),
            difficulty_score=current_difficulty,
            recommendation="",
            insights=[],
            performance_analysis={},
            learning_patterns={},
            memory_context={},
            llm_analysis=None,
            deep_ai_analysis=None
        )
        
        # Run the enhanced graph
        result = await self.graph.ainvoke(initial_state)
        
        # Convert difficulty_score to difficulty level
        difficulty_level = self._score_to_difficulty_level(result["difficulty_score"])
        
        return AgentOutput(
            next_review_time=result["next_review_time"],
            difficulty_score=result["difficulty_score"],
            difficulty=difficulty_level,
            recommendation=result["recommendation"],
            insights=result.get("insights", []),
            learning_patterns=result.get("learning_patterns", {})
        )


# Global agent instance - initialize lazily to handle missing credentials
cognify_agent = None

async def initialize_agent():
    """Initialize the agent asynchronously."""
    global cognify_agent
    
    if cognify_agent is not None:
        return cognify_agent
    
    try:
        # Check if we have required credentials
        if settings.llm_provider == "ollama":
            # For Ollama, we'll try to connect (but don't fail if not available)
            try:
                import httpx
                async with httpx.AsyncClient() as client:
                    response = await client.get(f"{settings.ollama_base_url}/api/tags", timeout=2.0)
                    if response.status_code != 200:
                        _logger.warning("Ollama server not responding properly, but will try to initialize anyway")
            except Exception as e:
                _logger.warning(f"Ollama connection check failed: {e}. Agent will initialize but may fail on first use.")
        elif settings.llm_provider == "gemini":
            if not settings.google_api_key:
                raise ValueError("GOOGLE_API_KEY must be set when using Gemini")
        
        cognify_agent = CognifyAgent()
        # Initialize LTM
        await cognify_agent.ltm.initialize()
        _logger.info("CognifyAgent initialized successfully")
        return cognify_agent
        
    except Exception as e:
        _logger.error(f"Failed to initialize CognifyAgent: {e}", exc_info=True)
        cognify_agent = None
        raise
