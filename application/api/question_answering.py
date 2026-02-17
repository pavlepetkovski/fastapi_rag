from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from application.api.authentication import get_current_user
from application.services.vector_store import vector_store
from application.services.generator import generate_text

router = APIRouter(prefix="/ask", tags=["Ask"])


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    top_k: int = 5


class AskResponse(BaseModel):
    question: str
    context: str
    answer: str


@router.post("", response_model=AskResponse)
def ask_question(request: AskRequest, current_user=Depends(get_current_user)):
    context = vector_store.build_rag_context(user_id=current_user.id, query=request.question, top_k=request.top_k,
                                             include_metadata=True)

    if not context:
        raise HTTPException(status_code=404, detail="No documents found for this user.")

    prompt = f"""
You are an AI assistant helping with documents and invoices.

Context:
{context}

Question:
{request.question}

Answer:
"""

    answer = generate_text(prompt)

    return AskResponse(question=request.question, context=context, answer=answer)
