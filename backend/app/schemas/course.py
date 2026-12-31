from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class LessonCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    content: str
    video_url: str = ""
    resource_url: str = ""
    duration_minutes: int = 15
    order_index: int = 1


class LessonOut(BaseModel):
    id: int
    module_id: int
    title: str
    content: str
    video_url: str
    resource_url: str
    duration_minutes: int
    order_index: int

    model_config = {"from_attributes": True}


class ModuleCreate(BaseModel):
    title: str = Field(min_length=2, max_length=255)
    description: str = ""
    order_index: int = 1


class ModuleOut(BaseModel):
    id: int
    course_id: int
    title: str
    description: str
    order_index: int
    lessons: List[LessonOut] = []

    model_config = {"from_attributes": True}


class CourseCreate(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str
    category: str
    level: str = "beginner"
    tags: str = ""
    estimated_hours: float = 4.0


class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    level: Optional[str] = None
    tags: Optional[str] = None
    estimated_hours: Optional[float] = None
    is_published: Optional[bool] = None


class CourseOut(BaseModel):
    id: int
    title: str
    description: str
    category: str
    level: str
    tags: str
    estimated_hours: float
    is_published: bool
    instructor_id: int
    created_at: datetime
    modules: List[ModuleOut] = []

    model_config = {"from_attributes": True}


class EnrollmentOut(BaseModel):
    id: int
    student_id: int
    course_id: int
    progress_percent: float
    enrolled_at: datetime
    course: Optional[CourseOut] = None

    model_config = {"from_attributes": True}
