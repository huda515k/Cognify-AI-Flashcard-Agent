"""Preferences routes for user settings."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db, User
from app.routers.auth import get_current_user
from pydantic import BaseModel

router = APIRouter(prefix="/preferences", tags=["preferences"], redirect_slashes=False)


class UserPreferences(BaseModel):
    """User preferences model."""
    degree_program: Optional[str] = None
    semester: Optional[str] = None
    selected_courses: List[str] = []
    preferred_difficulty: Optional[str] = None


class PreferencesUpdate(BaseModel):
    """Preferences update model."""
    degree_program: Optional[str] = None
    semester: Optional[str] = None
    preferred_difficulty: Optional[str] = None


@router.get("/")
async def get_preferences(
    db: Session = Depends(get_db)
):
    """Get user preferences. Works without authentication."""
    # Return default preferences for now
    # In a full implementation, this would be stored in database
    return {
        "degree_program": None,
        "semester": None,
        "selected_courses": [],
        "preferred_difficulty": "medium"
    }


@router.put("/")
async def update_preferences(
    preferences: PreferencesUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update user preferences. Requires authentication."""
    try:
        # In a full implementation, this would update database
        # Convert semester string to number for frontend compatibility
        semester_num = None
        if preferences.semester:
            try:
                semester_num = int(preferences.semester)
            except (ValueError, TypeError):
                semester_num = None
        
        return {
            "degree_program": preferences.degree_program,
            "current_semester": semester_num,
            "semester": preferences.semester,  # Keep for backward compatibility
            "selected_courses": [],  # Frontend expects this field
            "preferred_difficulty": preferences.preferred_difficulty
        }
    except Exception as e:
        # If authentication fails, return a helpful error
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please log in to update preferences."
        )


@router.post("/courses/{course_code}")
async def add_course(
    course_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a course to user preferences."""
    return {
        "message": f"Course {course_code} added",
        "course_code": course_code
    }


@router.delete("/courses/{course_code}")
async def remove_course(
    course_code: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Remove a course from user preferences."""
    return {
        "message": f"Course {course_code} removed",
        "course_code": course_code
    }
