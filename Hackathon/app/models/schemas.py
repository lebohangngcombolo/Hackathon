from pydantic import BaseModel, Field
from typing import Optional, Dict, List
from datetime import datetime
from enum import Enum


class QuestionType(str, Enum):
    MCQ = "MCQ"
    TEXT = "Text"
    CODING = "Coding"


class AssessmentType(str, Enum):
    MCQ = "MCQ"
    CODING = "Coding"
    SCENARIO = "Scenario"


class Difficulty(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"


class AssessmentPackCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: AssessmentType
    is_reusable: bool = True
    time_limit_minutes: int = 30
    passing_score: float = Field(default=70.0, ge=0, le=100)


class AssessmentQuestionCreate(BaseModel):
    pack_id: int
    question_text: str
    question_type: QuestionType
    correct_answer: str
    weight: float = Field(default=1.0, ge=0)
    options: Optional[Dict[str, str]] = None
    explanation: Optional[str] = None
    difficulty: Difficulty = Difficulty.MEDIUM
    category: str = "General Fintech"


class AssessmentAnswerSubmit(BaseModel):
    question_id: int
    answer_text: str


class AssessmentAttemptOut(BaseModel):
    attempt_id: int
    application_id: int
    pack_id: int
    score: Optional[float] = None
    status: str
    started_at: datetime
    completed_at: Optional[datetime] = None 