from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class QuestionCreate(BaseModel):
    prompt: str
    topic: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_option: str = Field(pattern="^[ABCD]$")
    explanation: str = ""


class QuestionOut(BaseModel):
    id: int
    assessment_id: int
    prompt: str
    topic: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str

    model_config = {"from_attributes": True}


class AssessmentCreate(BaseModel):
    title: str
    description: str = ""
    topic: str
    difficulty: str = "beginner"
    is_initial: bool = False
    course_id: Optional[int] = None
    questions: List[QuestionCreate] = []


class AssessmentOut(BaseModel):
    id: int
    title: str
    description: str
    topic: str
    difficulty: str
    is_initial: bool
    course_id: Optional[int]
    created_at: datetime
    questions: List[QuestionOut] = []

    model_config = {"from_attributes": True}


class AnswerSubmission(BaseModel):
    question_id: int
    selected_option: str = Field(pattern="^[ABCD]$")


class AssessmentSubmit(BaseModel):
    answers: List[AnswerSubmission]


class AssessmentResultOut(BaseModel):
    id: int
    student_id: int
    assessment_id: int
    score_percent: float
    correct_count: int
    total_questions: int
    weak_topics: str
    strong_topics: str
    submitted_at: datetime

    model_config = {"from_attributes": True}
