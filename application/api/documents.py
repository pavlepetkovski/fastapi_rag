import mlflow
import time

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from application.api.authentication import get_current_user
from application.services.vector_store import vector_store
from application.utils.pdf_utils import extract_pages_from_pdf
from application.services.chunking import semantic_chunk_text
from application.utils.mlflow_helper import mlflow_run

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", status_code=201)
async def upload_pdf(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    start_time = time.time()

    with mlflow_run(experiment_name="upload_document", run_name=f"user_{current_user.id}"):
        file_bytes = await file.read()
        pages = extract_pages_from_pdf(file_bytes)

        if not pages:
            raise HTTPException(status_code=400, detail="No extractable text found")

        collection = vector_store.get_collection(current_user.id)

        documents = []
        metadatas = []
        ids = []

        chunk_id = 0

        chunk_size = 900
        chunk_overlap = 150

        for page in pages:
            chunks = semantic_chunk_text(page["text"], chunk_size, chunk_overlap)

            for chunk in chunks:
                documents.append(chunk)
                metadatas.append(
                    {
                        "filename": file.filename,
                        "page": page["page"],
                    }
                )
                ids.append(f"{file.filename}_{chunk_id}")
                chunk_id += 1

        collection.add(documents=documents, metadatas=metadatas, ids=ids)

        mlflow.log_params({"embedding_model": "all-MiniLM-L6-v2", "chunk_size": chunk_size,
                           "chunk_overlap": chunk_overlap})

        mlflow.log_metrics({"num_pages": len(pages), "num_chunks": len(chunks),
                            "ingestion_time_sec": time.time() - start_time})

    return {"filename": file.filename, "pages_processed": len(pages), "chunks_stored": len(documents)}
