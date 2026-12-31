from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel

from app.schemas.course import CourseOut


class LearningPathItemOut(BaseModel):
    id: int
    topic: str
    level: str
    course_id: Optional[int]
    reason: str
    status: str
    order_index: int

    model_config = {"from_attributes": True}


class LearningPathOut(BaseModel):
    id: int
    student_id: int
    title: str
    target_level: str
    status: str
    created_at: datetime
    updated_at: datetime
    items: List[LearningPathItemOut] = []

    model_config = {"from_attributes": True}


class RecommendationOut(BaseModel):
    id: int
    student_id: int
    course_id: int
    score: float
    reason: str
    is_dismissed: bool
    created_at: datetime
    course: Optional[CourseOut] = None

    model_config = {"from_attributes": True}


class AIChatRequest(BaseModel):
    message: str
    topic: str = "General"
    conversation_id: Optional[int] = None


class AIMessageOut(BaseModel):
    id: int
    role: str
    content: str
    provider: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AIConversationOut(BaseModel):
    id: int
    title: str
    topic: str
    created_at: datetime
    updated_at: datetime
    messages: List[AIMessageOut] = []

    model_config = {"from_attributes": True}
