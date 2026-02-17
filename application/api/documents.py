from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from application.api.authentication import get_current_user
from application.services.vector_store import vector_store
from application.utils.pdf_utils import extract_pages_from_pdf
from application.services.chunking import semantic_chunk_text

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", status_code=201)
async def upload_pdf(file: UploadFile = File(...), current_user=Depends(get_current_user)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    file_bytes = await file.read()
    pages = extract_pages_from_pdf(file_bytes)

    if not pages:
        raise HTTPException(status_code=400, detail="No extractable text found")

    collection = vector_store.get_collection(current_user.id)

    documents = []
    metadatas = []
    ids = []

    chunk_id = 0

    for page in pages:
        chunks = semantic_chunk_text(page["text"])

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

    return {"filename": file.filename, "pages_processed": len(pages), "chunks_stored": len(documents)}
