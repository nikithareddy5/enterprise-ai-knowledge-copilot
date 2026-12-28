from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.config import UPLOAD_DIR, MAX_UPLOAD_SIZE
from app.services.pdf_service import extract_pdf_text

router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...)):

    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = await file.read(MAX_UPLOAD_SIZE + 1)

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
            detail="No extractable text found in PDF"
        )

    return {
        "document_id": document_id,
        "filename": filename,
        "status": "extracted",
        "pages_with_text": len(pages),
        "characters": sum(len(p["text"]) for p in pages),
        "preview": pages[0]["text"][:500]
    }
