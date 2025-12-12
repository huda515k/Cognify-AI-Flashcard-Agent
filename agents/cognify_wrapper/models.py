"""Pydantic models for the Cognify Agent."""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class DifficultyLevel(str, Enum):
    """Difficulty levels for flashcards."""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class CardStatus(str, Enum):
    """Status of flashcard review."""
    NEW = "new"
    LEARNING = "learning"
    REVIEW = "review"
    MASTERED = "mastered"


class AgentInput(BaseModel):
    """Input for the Cognify Agent."""
    user_id: str
    flashcard_id: str
    response_accuracy: float = Field(..., ge=0.0, le=1.0)
    response_time: float = Field(..., gt=0.0)
    current_difficulty: Optional[float] = Field(None, ge=0.0, le=1.0)


class AgentOutput(BaseModel):
    """Output from the Cognify Agent."""
    next_review_time: datetime
    difficulty_score: float = Field(..., ge=0.0, le=1.0)
    difficulty: DifficultyLevel
    recommendation: str
    insights: Optional[List[str]] = Field(default_factory=list)
    learning_patterns: Optional[Dict[str, Any]] = Field(default_factory=dict)

