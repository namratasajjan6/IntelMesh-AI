"""Upload endpoint — accept PDF/text files and expand the knowledge base."""

import logging

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel

from app.deps import require_auth
from app.services.document_processor import (
    validate_file,
    extract_text,
    clean_text,
    split_into_chunks,
    compute_content_hash,
    build_chunk_metadata,
)
from app.rag.updater import append_to_index, is_duplicate, get_uploaded_documents, delete_document

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


class UploadResponse(BaseModel):
    message: str
    filename: str
    chunks_added: int
    total_chunks: int


class UploadedDoc(BaseModel):
    filename: str
    source: str
    upload_timestamp: str
    num_chunks: int


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    _user: str = Depends(require_auth),
):
    """
    Upload a PDF or text file to expand the knowledge base.

    Steps:
    1. Validate file type and size
    2. Extract and clean text
    3. Split into chunks
    4. Check for duplicates
    5. Embed and append to FAISS index
    """
    # Validate extension
    ext = validate_file(file.filename or "")
    if ext is None:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type. Only .pdf and .txt files are allowed.",
        )

    # Read file bytes with size check
    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File exceeds 20 MB size limit.")
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # Extract text
    try:
        raw_text = extract_text(file_bytes, ext)
    except Exception as e:
        logger.error("Text extraction failed for '%s': %s", file.filename, e)
        raise HTTPException(status_code=422, detail=f"Could not extract text: {e}")

    if not raw_text.strip():
        raise HTTPException(status_code=422, detail="No readable text found in file.")

    # Clean and chunk
    cleaned = clean_text(raw_text)
    chunks = split_into_chunks(cleaned)

    if not chunks:
        raise HTTPException(status_code=422, detail="File produced no usable text chunks.")

    # Deduplication check
    content_hash = compute_content_hash(cleaned)
    if is_duplicate(content_hash):
        raise HTTPException(
            status_code=409,
            detail=f"Document '{file.filename}' has already been uploaded.",
        )

    # Build metadata and append
    metadata = build_chunk_metadata(file.filename or "unknown", len(chunks), content_hash)

    try:
        chunks_added = append_to_index(chunks, metadata)
    except Exception as e:
        logger.error("FAISS update failed: %s", e)
        raise HTTPException(status_code=500, detail="Failed to update knowledge base.")

    logger.info("Upload complete: '%s' → %d chunks", file.filename, chunks_added)

    return UploadResponse(
        message="Document added to knowledge base",
        filename=file.filename or "unknown",
        chunks_added=chunks_added,
        total_chunks=chunks_added,
    )


@router.get("/uploads", response_model=list[UploadedDoc])
async def list_uploads(_user: str = Depends(require_auth)):
    """Return a list of all user-uploaded documents."""
    docs = get_uploaded_documents()
    return [
        UploadedDoc(
            filename=d.get("filename", "unknown"),
            source=d.get("source", "user_upload"),
            upload_timestamp=d.get("upload_timestamp", ""),
            num_chunks=d.get("num_chunks", 0),
        )
        for d in docs
    ]


@router.delete("/uploads/{filename:path}")
async def delete_upload(filename: str, _user: str = Depends(require_auth)):
    """Remove a document from the knowledge base and FAISS index."""
    if not delete_document(filename):
        raise HTTPException(status_code=404, detail=f"Document '{filename}' not found.")
    logger.info("Deleted document: '%s'", filename)
    return {"message": f"Document '{filename}' removed from knowledge base."}
