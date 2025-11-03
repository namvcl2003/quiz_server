from pydantic import BaseModel, Field
from typing import Optional

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    user_id: str
    use_ai: bool = True
    temperature: float = 0.7

class ChatResponse(BaseModel):
    response: str
    source: str
    model: Optional[str] = None