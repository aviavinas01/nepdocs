import hashlib
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.exc import SQLAlchemyError

from app.database.postgres import SessionLocal
from app.documents.registry import DocumentRegistry
from app.models.documents import DocumentStatus
from app.security import require_admin_key

router = APIRouter(tags=["documents"])
MAX_UPLOAD_SIZE = 20 * 1024 * 1024
RAW_DIRECTORY = Path(__file__).resolve().parents[3] / "data" / "raw"


@router.post("/documents/upload", dependencies=[Depends(require_admin_key)])
async def upload_document(file: UploadFile = File(...)) -> dict:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF uploads are accepted.")

    content = await file.read(MAX_UPLOAD_SIZE + 1)
    if len(content) > MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=413, detail="PDF exceeds the 20 MB upload limit.")
    if not content.startswith(b"%PDF-"):
        raise HTTPException(status_code=400, detail="File is not a valid PDF.")

    RAW_DIRECTORY.mkdir(parents=True, exist_ok=True)
    file_hash = hashlib.sha256(content).hexdigest()
    stored_path = RAW_DIRECTORY / f"{uuid.uuid4()}.pdf"
    with stored_path.open("wb") as output:
        output.write(content)

    try:
        with SessionLocal() as session:
            document, created = DocumentRegistry().register(
                session,
                title=file.filename,
                original_filename=file.filename,
                file_hash=file_hash,
                status=DocumentStatus.DRAFT,
            )
    except SQLAlchemyError as exc:
        stored_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=503,
            detail="Document registry is unavailable.",
        ) from exc

    return {
        "document_id": document.document_id,
        "file_hash": file_hash,
        "created": created,
        "stored": created,
    }


@router.get("/documents")
def list_documents() -> dict:
    return {
        "items": [],
        "status": "registry_not_connected",
        "message": "Connect PostgreSQL before listing documents.",
    }