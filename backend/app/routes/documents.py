from uuid import uuid4
import logging

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
    Query
)

from app.config import UPLOAD_DIR, MAX_UPLOAD_SIZE
from app.services.pdf_service import extract_pdf_text
from app.services.chunk_service import chunk_pages

from app.services.vector_service import (
    store_document,
    delete_document,
    search_documents,
    get_chunk_count
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload", status_code=201)
def upload_document(file: UploadFile = File(...)):

    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = file.file.read(MAX_UPLOAD_SIZE + 1)

    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 20 MB upload limit"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    document_id = str(uuid4())
    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    try:
        file_path.write_bytes(content)
        pages = extract_pdf_text(file_path)

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="Unable to process PDF"
        )

    if not pages:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="No extractable text found"
        )

    chunks = chunk_pages(pages)

    try:
        indexed_chunks = store_document(
            document_id,
            filename,
            chunks
        )

    except Exception:
        logger.exception("Document indexing failed")

        try:
            delete_document(document_id)
        except Exception:
            logger.exception("Index cleanup failed")

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=503,
            detail="Document indexing failed"
        )

    return {
        "document_id": document_id,
        "filename": filename,
        "status": "indexed",
        "pages_with_text": len(pages),
        "chunks": indexed_chunks
    }


@router.get("/stats")
def document_stats():

    return {
        "total_chunks": get_chunk_count()
    }


@router.get("/search")
def search(
    q: str = Query(min_length=1, max_length=2000),
    top_k: int = Query(default=5, ge=1, le=20)
):

    try:
        matches = search_documents(q, top_k)

    except Exception:
        logger.exception("Document search failed")

        raise HTTPException(
            status_code=503,
            detail="Document search unavailable"
        )

    return {
        "question": q,
        "matches": matches
    }
