"""Simple models for curriculum data."""

from typing import List, Optional
from pydantic import BaseModel


class Course(BaseModel):
    """Course model for curriculum."""
    code: str
    name: str
    credit_hours: str
    semester: int


class Semester(BaseModel):
    """Semester model containing courses."""
    number: int
    courses: List[Course]
    
    @property
    def semester(self):
        return self.number
