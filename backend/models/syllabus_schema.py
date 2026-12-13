
from typing import Optional
from pydantic import BaseModel, Field


class Unit(BaseModel):

    unit_number: int

    unit_title: Optional[str] = None

    topics: list[str] = Field(default_factory=list)


class Syllabus(BaseModel):

    university: Optional[str] = None
    
    institution: Optional[str] = None

    subject: Optional[str] = None

    course_code: Optional[str] = None

    overview: Optional[str] = None

    prerequisites: Optional[str] = None

    course_objectives: list[str] = Field(default_factory=list)

    course_outcomes: list[str] = Field(default_factory=list)

    units: list[Unit] = Field(default_factory=list)
