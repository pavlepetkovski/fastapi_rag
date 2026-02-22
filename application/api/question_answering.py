import time
from typing import List

import mlflow
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from application.api.authentication import get_current_user
from application.core.config import get_openai_model_settings
from application.services.vector_store import vector_store
from application.services.generator import generate_text, rag_qa_prompt
from application.services.named_entity_recognition import ner_model, extract_ner
from application.utils.mlflow_helper import mlflow_run

router = APIRouter(prefix="/ask", tags=["Ask"])


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    top_k: int = 5


class Entity(BaseModel):
    text: str
    label: str
    start: int
    end: int


class AskResponse(BaseModel):
    question: str
    context: str
    answer: str
    entities: List[Entity]


@router.post("", response_model=AskResponse)
def ask_question(request: AskRequest, current_user=Depends(get_current_user)):
    start_time = time.time()

    with mlflow_run(experiment_name="question_answering", run_name=f"user_{current_user.id}"):
        model_name, max_tokens, temperature = get_openai_model_settings()
        context = vector_store.build_rag_context(user_id=current_user.id, query=request.question, top_k=request.top_k,
                                                 include_metadata=True)

        if not context:
            raise HTTPException(status_code=404, detail="No documents found for this user.")

        prompt = rag_qa_prompt.format(context=context, question=request.question)
        answer = generate_text(prompt, model_name, max_tokens, temperature)
        extract_ner_start_time = time.time()
        extracted_entities = extract_ner(answer, ner_model)
        mlflow.log_params({"top_k": request.top_k, "prompt_template_version": "v1",
                           "embedding_model": "all-MiniLM-L6-v2", "ner_model": ner_model.meta['name'],
                           "openai_model": model_name, "openai_max_tokens": max_tokens,
                           "openai_temperature": temperature})

        mlflow.log_metrics({"context_length": len(context), "total_latency_sec": time.time() - start_time,
                            "question_answering_latency": extract_ner_start_time - start_time,
                            "ner_extraction_latency:": time.time() - extract_ner_start_time})

        mlflow.log_text(prompt, "prompt.txt")
        mlflow.log_text(answer, "answer.txt")
        mlflow.log_dict({"entities": extracted_entities}, artifact_file="ner_outputs/entities.json")

        entities = [Entity(text=item["text"], label=item["label"], start=item["start"], end=item["end"]) for item in
                    extracted_entities['entities']]
        return AskResponse(question=request.question, context=context, answer=answer, entities=entities)
