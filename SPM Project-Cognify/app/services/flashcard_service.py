"""Flashcard service for CRUD operations and learning logic."""

from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from app.database import Flashcard, ReviewSession, User
from app.models import FlashcardCreate, FlashcardUpdate, ReviewSessionCreate, LearningAnalytics
# Try to use advanced Cognify agent, fallback to simple logic if not available
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../..'))

ADVANCED_AGENT_AVAILABLE = False
cognify_agent = None
initialize_agent = None

try:
    from agents.cognify_wrapper.cognify_agent import cognify_agent, initialize_agent
    ADVANCED_AGENT_AVAILABLE = True
except ImportError:
    try:
        from app.agents.cognify_agent import cognify_agent
        ADVANCED_AGENT_AVAILABLE = True
    except ImportError:
        # No agent available - will use simple logic
        ADVANCED_AGENT_AVAILABLE = False
        cognify_agent = None


class FlashcardService:
    """Service for flashcard operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_flashcard(self, flashcard: FlashcardCreate, user_id: int) -> Flashcard:
        """Create a new flashcard."""
        db_flashcard = Flashcard(
            front=flashcard.front,
            back=flashcard.back,
            tags=flashcard.tags,
            difficulty=flashcard.difficulty,
            user_id=user_id
        )
        self.db.add(db_flashcard)
        self.db.commit()
        self.db.refresh(db_flashcard)
        return db_flashcard
    
    def get_flashcard(self, flashcard_id: int, user_id: int) -> Optional[Flashcard]:
        """Get a flashcard by ID."""
        return self.db.query(Flashcard).filter(
            and_(Flashcard.id == flashcard_id, Flashcard.user_id == user_id)
        ).first()
    
    def get_flashcards(self, user_id: int, skip: int = 0, limit: int = 100) -> List[Flashcard]:
        """Get all flashcards for a user."""
        return self.db.query(Flashcard).filter(
            Flashcard.user_id == user_id
        ).offset(skip).limit(limit).all()
    
    def update_flashcard(self, flashcard_id: int, flashcard_update: FlashcardUpdate, user_id: int) -> Optional[Flashcard]:
        """Update a flashcard."""
        db_flashcard = self.get_flashcard(flashcard_id, user_id)
        if not db_flashcard:
            return None
        
        update_data = flashcard_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_flashcard, field, value)
        
        db_flashcard.updated_at = datetime.now()
        self.db.commit()
        self.db.refresh(db_flashcard)
        return db_flashcard
    
    def delete_flashcard(self, flashcard_id: int, user_id: int) -> bool:
        """Delete a flashcard."""
        db_flashcard = self.get_flashcard(flashcard_id, user_id)
        if not db_flashcard:
            return False
        
        self.db.delete(db_flashcard)
        self.db.commit()
        return True
    
    def get_due_flashcards(self, user_id: int, min_difficulty_score: Optional[float] = None, max_difficulty_score: Optional[float] = None) -> List[Flashcard]:
        """Get flashcards that are due for review.
        
        Args:
            user_id: User ID
            min_difficulty_score: Optional minimum difficulty_score filter (0.0-1.0)
            max_difficulty_score: Optional maximum difficulty_score filter (0.0-1.0)
        """
        now = datetime.now()
        query = self.db.query(Flashcard).filter(
            and_(
                Flashcard.user_id == user_id,
                or_(
                    Flashcard.next_review_time <= now,
                    Flashcard.next_review_time.is_(None)
                )
            )
        )
        
        # Optional difficulty_score filtering
        if min_difficulty_score is not None:
            query = query.filter(Flashcard.difficulty_score >= min_difficulty_score)
        if max_difficulty_score is not None:
            query = query.filter(Flashcard.difficulty_score <= max_difficulty_score)
        
        return query.all()
    
    def process_review(self, review_data: ReviewSessionCreate, user_id: int) -> dict:
        """Process a review session using the Cognify Agent."""
        # Create review session record
        db_review = ReviewSession(
            flashcard_id=review_data.flashcard_id,
            user_id=user_id,
            response_accuracy=review_data.response_accuracy,
            response_time=review_data.response_time
        )
        self.db.add(db_review)
        
        # Get the flashcard
        flashcard = self.get_flashcard(review_data.flashcard_id, user_id)
        if not flashcard:
            raise ValueError("Flashcard not found")
        
        # Update flashcard statistics
        flashcard.review_count += 1
        if review_data.response_accuracy >= 0.7:  # Consider 70% as correct
            flashcard.correct_count += 1
        
        # Use Advanced Cognify Agent from agents/cognify_wrapper
        try:
            if ADVANCED_AGENT_AVAILABLE:
                try:
                    from agents.cognify_wrapper.models import AgentInput, AgentOutput as AdvancedAgentOutput
                    agent_input = AgentInput(
                        user_id=str(user_id),
                        flashcard_id=str(review_data.flashcard_id),
                        response_accuracy=review_data.response_accuracy,
                        response_time=review_data.response_time,
                        current_difficulty=flashcard.difficulty_score
                    )
                    
                    # Initialize agent if needed
                    if cognify_agent is None:
                        import asyncio
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                        loop.run_until_complete(initialize_agent())
                    
                    # Run async agent
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    
                    advanced_output = loop.run_until_complete(cognify_agent.process_review(agent_input))
                    
                    # Convert Advanced AgentOutput to local AgentOutput format
                    # Include all advanced features (insights, learning_patterns)
                    from app.models import AgentOutput, DifficultyLevel
                    agent_output = AgentOutput(
                        next_review_time=advanced_output.next_review_time,
                        difficulty_score=advanced_output.difficulty_score,
                        difficulty=DifficultyLevel(advanced_output.difficulty.value if hasattr(advanced_output.difficulty, 'value') else str(advanced_output.difficulty)),
                        recommendation=advanced_output.recommendation
                    )
                    
                    # Store advanced features for frontend
                    # These will be included in the response
                    agent_output.insights = getattr(advanced_output, 'insights', [])
                    agent_output.learning_patterns = getattr(advanced_output, 'learning_patterns', {})
                except Exception as e:
                    import logging
                    logging.warning(f"Advanced agent failed, using local agent: {e}")
                    # Fallback to local agent
                    from app.models import AgentInput
                    agent_input = AgentInput(
                        user_id=str(user_id),
                        flashcard_id=str(review_data.flashcard_id),
                        response_accuracy=review_data.response_accuracy,
                        response_time=review_data.response_time,
                        current_difficulty=flashcard.difficulty_score
                    )
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                    except RuntimeError:
                        loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(loop)
                    agent_output = loop.run_until_complete(cognify_agent.process_review(agent_input))
            else:
                # Use local Cognify agent
                from app.models import AgentInput
                agent_input = AgentInput(
                    user_id=str(user_id),
                    flashcard_id=str(review_data.flashcard_id),
                    response_accuracy=review_data.response_accuracy,
                    response_time=review_data.response_time,
                    current_difficulty=flashcard.difficulty_score
                )
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                except RuntimeError:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                agent_output = loop.run_until_complete(cognify_agent.process_review(agent_input))
        except Exception as e:
            # Fallback to simulation if agent fails
            import logging
            logging.warning(f"Cognify agent failed, using simulation: {e}")
            agent_output_dict = self._simulate_agent_response({
                "user_id": str(user_id),
                "flashcard_id": str(review_data.flashcard_id),
                "response_accuracy": review_data.response_accuracy,
                "response_time": review_data.response_time
            })
            from app.models import AgentOutput, DifficultyLevel
            from datetime import datetime
            # Convert dict to AgentOutput
            agent_output = AgentOutput(
                next_review_time=agent_output_dict["next_review_time"],
                difficulty_score=agent_output_dict["difficulty_score"],
                difficulty=self._score_to_difficulty_level(agent_output_dict["difficulty_score"]),
                recommendation=agent_output_dict["recommendation"]
            )
        
        # Update flashcard with agent recommendations
        flashcard.difficulty_score = agent_output.difficulty_score
        flashcard.difficulty = agent_output.difficulty  # Update difficulty enum based on score
        flashcard.next_review_time = agent_output.next_review_time
        
        # Update status based on performance
        if review_data.response_accuracy >= 0.9 and flashcard.review_count >= 3:
            flashcard.status = "mastered"
        elif review_data.response_accuracy >= 0.7:
            flashcard.status = "learning"
        else:
            flashcard.status = "new"
        
        self.db.commit()
        
        return {
            "review_session": db_review,
            "agent_output": agent_output,
            "updated_flashcard": flashcard
        }
    
    def _score_to_difficulty_level(self, difficulty_score: float):
        """Convert difficulty_score (0.0-1.0) to DifficultyLevel enum."""
        from app.models import DifficultyLevel
        if difficulty_score <= 0.33:
            return DifficultyLevel.EASY
        elif difficulty_score <= 0.66:
            return DifficultyLevel.MEDIUM
        else:
            return DifficultyLevel.HARD
    
    def _simulate_agent_response(self, agent_input: dict) -> dict:
        """Simulate agent response (placeholder for actual agent integration)."""
        accuracy = agent_input["response_accuracy"]
        response_time = agent_input["response_time"]
        
        # Simple algorithm for demonstration
        if accuracy >= 0.8:
            next_review_hours = 24 * 2  # 2 days
            difficulty_score = min(1.0, 0.5 + accuracy * 0.5)
        elif accuracy >= 0.6:
            next_review_hours = 24  # 1 day
            difficulty_score = 0.5
        else:
            next_review_hours = 6  # 6 hours
            difficulty_score = max(0.0, 0.5 - (0.6 - accuracy) * 0.5)
        
        next_review_time = datetime.now() + timedelta(hours=next_review_hours)
        
        if accuracy >= 0.9:
            recommendation = "Excellent! You've mastered this concept."
        elif accuracy >= 0.7:
            recommendation = "Good progress! Keep practicing."
        elif accuracy >= 0.5:
            recommendation = "You're making progress. Review the fundamentals."
        else:
            recommendation = "This needs more attention. Consider breaking it down."
        
        return {
            "next_review_time": next_review_time,
            "difficulty_score": difficulty_score,
            "recommendation": recommendation
        }
    
    def get_learning_analytics(self, user_id: int) -> LearningAnalytics:
        """Get learning analytics for a user."""
        flashcards = self.get_flashcards(user_id)
        
        total_cards = len(flashcards)
        mastered_cards = len([f for f in flashcards if f.status == "mastered"])
        learning_cards = len([f for f in flashcards if f.status == "learning"])
        review_cards = len([f for f in flashcards if f.status == "review"])
        
        # Calculate average accuracy from recent reviews
        recent_reviews = self.db.query(ReviewSession).filter(
            ReviewSession.user_id == user_id
        ).order_by(ReviewSession.created_at.desc()).limit(10).all()
        
        if recent_reviews:
            average_accuracy = sum(r.response_accuracy for r in recent_reviews) / len(recent_reviews)
        else:
            average_accuracy = 0.0
        
        # Calculate study streak (simplified)
        study_streak = 0  # This would require more complex logic
        
        return LearningAnalytics(
            user_id=user_id,
            total_cards=total_cards,
            mastered_cards=mastered_cards,
            learning_cards=learning_cards,
            review_cards=review_cards,
            average_accuracy=average_accuracy,
            study_streak=study_streak,
            last_study_date=None,  # Would need to track this
            performance_trend=[]  # Would need historical data
        )
