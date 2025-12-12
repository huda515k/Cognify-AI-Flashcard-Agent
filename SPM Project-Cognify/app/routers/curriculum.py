"""Curriculum routes for semester courses."""

from fastapi import APIRouter, HTTPException, status
from typing import List
from app.curriculum import get_semester_courses, get_curriculum
from app.simple_models import Course

router = APIRouter(prefix="/curriculum", tags=["curriculum"])


@router.get("/semester/{semester}", response_model=List[Course])
async def get_semester_courses_endpoint(semester: int):
    """Get courses for a specific semester."""
    if semester < 1 or semester > 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Semester must be between 1 and 8"
        )
    
    courses = get_semester_courses(semester)
    if not courses:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No courses found for semester {semester}"
        )
    
    return courses


@router.get("/")
async def get_all_curriculum():
    """Get the complete curriculum for all semesters."""
    curriculum = get_curriculum()
    # Convert to dict format for JSON serialization
    result = {}
    for sem_num, semester in curriculum.items():
        result[sem_num] = {
            "semester": semester.semester,
            "courses": [
                {
                    "code": course.code,
                    "name": course.name,
                    "credit_hours": course.credit_hours,
                    "semester": course.semester
                }
                for course in semester.courses
            ]
        }
    return result
