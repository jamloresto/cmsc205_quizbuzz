from pydantic import BaseModel, Field
from typing import Optional

class CreateRoomIn(BaseModel):
    room_code: str = Field(..., examples=["ABC123"])
    teacher_id: str = Field(..., examples=["t-001"])

class JoinRoomIn(BaseModel):
    client_id: str = Field(..., examples=["s-001"])
    role: str = Field(..., pattern="^(teacher|student)$")

class StartRoundIn(BaseModel):
    question: Optional[int] = None
