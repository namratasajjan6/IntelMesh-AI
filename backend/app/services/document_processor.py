"""Document processing — extract text from uploads, clean, and chunk."""

import hashlib
import logging
import re
from pathlib import Path
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".pdf", ".txt"}
CHUNK_SIZE = 400
CHUNK_OVERLAP = 80


def validate_file(filename: str) -> str | None:
    """Return the file extension if valid, or None."""
    ext = Path(filename).suffix.lower()
    return ext if ext in ALLOWED_EXTENSIONS else None


def extract_text(file_bytes: bytes, extension: str) -> str:
    """Extract raw text from uploaded file bytes."""
    if extension == ".txt":
        return file_bytes.decode("utf-8", errors="replace")

    if extension == ".pdf":
        from pypdf import PdfReader
        import io

        reader = PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            text = page.extract_text()
            if text:
                pages.append(text)
        return "\n\n".join(pages)

    raise ValueError(f"Unsupported file type: {extension}")


def clean_text(raw_text: str) -> str:
    """Normalize whitespace and strip control characters."""
    text = re.sub(r"[^\S\n]+", " ", raw_text)  # collapse horizontal whitespace
    text = re.sub(r"\n{3,}", "\n\n", text)  # cap consecutive newlines
    return text.strip()


def split_into_chunks(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into overlapping chunks by character count."""
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        start += chunk_size - overlap
    return chunks


def compute_content_hash(text: str) -> str:
    """SHA-256 hash of cleaned text for deduplication."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_chunk_metadata(filename: str, num_chunks: int, content_hash: str) -> dict:
    """Build metadata dict for a processed upload."""
    return {
        "source": "user_upload",
        "filename": filename,
        "upload_timestamp": datetime.now(timezone.utc).isoformat(),
        "content_hash": content_hash,
        "num_chunks": num_chunks,
    }
