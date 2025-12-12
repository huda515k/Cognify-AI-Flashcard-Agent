"""Flashcard routes."""

from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, User
from app.models import (
    Flashcard, FlashcardCreate, FlashcardUpdate, 
    ReviewSessionCreate, LearningAnalytics
)
from app.services.flashcard_service import FlashcardService
from app.routers.auth import get_current_user

router = APIRouter(prefix="/flashcards", tags=["flashcards"])


@router.post("/", response_model=Flashcard)
async def create_flashcard(
    flashcard: FlashcardCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new flashcard. Requires authentication."""
    service = FlashcardService(db)
    return service.create_flashcard(flashcard, current_user.id)


@router.get("/", response_model=List[Flashcard])
async def get_flashcards(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all flashcards for the current user. Requires authentication."""
    service = FlashcardService(db)
    return service.get_flashcards(current_user.id, skip, limit)


@router.get("/due", response_model=List[Flashcard])
async def get_due_flashcards(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get flashcards that are due for review. Requires authentication."""
    service = FlashcardService(db)
    return service.get_due_flashcards(current_user.id)


@router.get("/{flashcard_id}", response_model=Flashcard)
async def get_flashcard(
    flashcard_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific flashcard. Requires authentication."""
    service = FlashcardService(db)
    flashcard = service.get_flashcard(flashcard_id, current_user.id)
    if not flashcard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found"
        )
    return flashcard


@router.put("/{flashcard_id}", response_model=Flashcard)
async def update_flashcard(
    flashcard_id: int,
    flashcard_update: FlashcardUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a flashcard. Requires authentication."""
    service = FlashcardService(db)
    flashcard = service.update_flashcard(flashcard_id, flashcard_update, current_user.id)
    if not flashcard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found"
        )
    return flashcard


@router.delete("/{flashcard_id}")
async def delete_flashcard(
    flashcard_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a flashcard. Requires authentication."""
    service = FlashcardService(db)
    success = service.delete_flashcard(flashcard_id, current_user.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found"
        )
    return {"message": "Flashcard deleted successfully"}


@router.post("/{flashcard_id}/review")
async def submit_review(
    flashcard_id: int,
    review_data: ReviewSessionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit a review session for a flashcard. Requires authentication."""
    service = FlashcardService(db)
    
    # Ensure the flashcard belongs to the user
    flashcard = service.get_flashcard(flashcard_id, current_user.id)
    if not flashcard:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Flashcard not found"
        )
    
    # Update review data with flashcard_id
    review_data.flashcard_id = flashcard_id
    
    try:
        result = service.process_review(review_data, current_user.id)
        agent_output = result["agent_output"]
        
        # Include all advanced features in response
        response = {
            "message": "Review submitted successfully",
            "agent_output": {
                "next_review_time": agent_output.next_review_time.isoformat(),
                "difficulty_score": agent_output.difficulty_score,
                "difficulty": agent_output.difficulty.value,
                "recommendation": agent_output.recommendation,
                "insights": getattr(agent_output, 'insights', []),
                "learning_patterns": getattr(agent_output, 'learning_patterns', {})
            },
            "updated_flashcard": result["updated_flashcard"]
        }
        return response
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/analytics/learning", response_model=LearningAnalytics)
async def get_learning_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get learning analytics for the current user. Requires authentication."""
    service = FlashcardService(db)
    return service.get_learning_analytics(current_user.id)
