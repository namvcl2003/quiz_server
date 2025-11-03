# quiz_model.py
from pydantic import BaseModel
from typing import Optional


class ExamRequest(BaseModel):
    """
    Payload gửi tới endpoint /quiz/generate
    """
    exam_name: str
    description: Optional[str] = "Sinh tự động"
    duration: int = 30
    pass_exam: Optional[str] = None
    user_create: int = 1
    subject: str
    topic: str
    num_questions: int = 10