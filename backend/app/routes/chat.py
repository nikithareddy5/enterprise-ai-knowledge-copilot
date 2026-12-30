import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.rag_service import answer_question

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"]
)


class ChatRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=2000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=3
    )


@router.post("/ask")
def ask_question(request: ChatRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        return answer_question(
            question,
            request.top_k
        )

    except Exception:
        logger.exception("RAG generation failed")

        raise HTTPException(
            status_code=503,
            detail="AI answer generation unavailable"
        )
