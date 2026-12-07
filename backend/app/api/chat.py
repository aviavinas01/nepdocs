from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.generation.generator import REFUSAL
from app.schemas.response import GroundedAnswer

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)
    fiscal_year: str | None = None


@router.post("/chat", response_model=GroundedAnswer)
def chat(request: ChatRequest) -> GroundedAnswer:
    return REFUSAL.model_copy(deep=True)