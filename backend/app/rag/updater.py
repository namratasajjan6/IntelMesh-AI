"""Thread-safe FAISS index updater — appends new embeddings without overwriting."""

import json
import logging
import threading
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from app.rag.loader import DATA_DIR, INDEX_PATH, METADATA_PATH, SOURCES_PATH

logger = logging.getLogger(__name__)

# Lock for thread-safe FAISS index writes
_index_lock = threading.Lock()

# Upload metadata store
UPLOAD_META_PATH = DATA_DIR / "upload_metadata.json"
CHUNK_FILENAMES_PATH = DATA_DIR / "chunk_filenames.json"


def _get_embedding_model() -> SentenceTransformer:
    """Reuse the same model the retriever uses."""
    from app.rag.retriever import _get_model
    return _get_model()


def _load_upload_metadata() -> list[dict]:
    """Load the list of previously uploaded document metadata."""
    if UPLOAD_META_PATH.exists():
        with open(UPLOAD_META_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def _save_upload_metadata(metadata: list[dict]) -> None:
    UPLOAD_META_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(UPLOAD_META_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)


def is_duplicate(content_hash: str) -> bool:
    """Check if a document with this hash was already uploaded."""
    existing = _load_upload_metadata()
    return any(m.get("content_hash") == content_hash for m in existing)


def get_uploaded_documents() -> list[dict]:
    """Return the list of all uploaded document metadata records."""
    return _load_upload_metadata()


def append_to_index(chunks: list[str], metadata: dict) -> int:
    """
    Embed chunks, append to FAISS index, and persist everything to disk.

    Returns the number of new vectors added.
    """
    model = _get_embedding_model()
    embeddings = model.encode(chunks, normalize_embeddings=True)
    vectors = np.array(embeddings, dtype=np.float32)
    dimension = vectors.shape[1]

    with _index_lock:
        # Load or create FAISS index
        if INDEX_PATH.exists():
            index = faiss.read_index(str(INDEX_PATH))
        else:
            index = faiss.IndexFlatIP(dimension)  # inner-product for cosine sim on normalized vecs

        # Load or create chunks list
        if METADATA_PATH.exists():
            with open(METADATA_PATH, "r", encoding="utf-8") as f:
                existing_chunks = json.load(f)
        else:
            existing_chunks = []

        # Load or create source labels
        if SOURCES_PATH.exists():
            with open(SOURCES_PATH, "r", encoding="utf-8") as f:
                existing_sources = json.load(f)
        else:
            # All prior chunks are from the original manual
            existing_sources = ["manual"] * len(existing_chunks)

        # Load or create chunk filenames (parallel to chunks)
        if CHUNK_FILENAMES_PATH.exists():
            with open(CHUNK_FILENAMES_PATH, "r", encoding="utf-8") as f:
                existing_filenames = json.load(f)
        else:
            existing_filenames = [None] * len(existing_chunks)

        # Append new vectors
        index.add(vectors)
        existing_chunks.extend(chunks)
        existing_sources.extend(["user_upload"] * len(chunks))
        existing_filenames.extend([metadata.get("filename")] * len(chunks))

        # Persist index, chunks, sources, and filenames
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(INDEX_PATH))
        with open(METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(existing_chunks, f, ensure_ascii=False)
        with open(SOURCES_PATH, "w", encoding="utf-8") as f:
            json.dump(existing_sources, f, ensure_ascii=False)
        with open(CHUNK_FILENAMES_PATH, "w", encoding="utf-8") as f:
            json.dump(existing_filenames, f, ensure_ascii=False)

        # Update upload metadata
        upload_meta = _load_upload_metadata()
        upload_meta.append(metadata)
        _save_upload_metadata(upload_meta)

        # Reload the in-memory index so future queries see the new data
        from app.rag.loader import load_index
        load_index()

        logger.info(
            "Appended %d vectors for '%s' — index now has %d total vectors",
            len(chunks), metadata.get("filename", "?"), index.ntotal,
        )

    return len(chunks)


def delete_document(filename: str) -> bool:
    """
    Remove all chunks belonging to a document and rebuild the FAISS index.
    Returns True if the document was found and removed, False otherwise.
    """
    with _index_lock:
        upload_meta = _load_upload_metadata()
        if not any(m.get("filename") == filename for m in upload_meta):
            return False

        # Load existing data
        if not METADATA_PATH.exists():
            return False
        with open(METADATA_PATH, "r", encoding="utf-8") as f:
            chunks = json.load(f)

        sources = []
        if SOURCES_PATH.exists():
            with open(SOURCES_PATH, "r", encoding="utf-8") as f:
                sources = json.load(f)
        else:
            sources = ["manual"] * len(chunks)

        filenames = []
        if CHUNK_FILENAMES_PATH.exists():
            with open(CHUNK_FILENAMES_PATH, "r", encoding="utf-8") as f:
                filenames = json.load(f)
        else:
            filenames = [None] * len(chunks)

        # Determine which chunk indices to keep
        keep = [i for i, fn in enumerate(filenames) if fn != filename]

        new_chunks = [chunks[i] for i in keep]
        new_sources = [sources[i] for i in keep] if sources else []
        new_filenames = [filenames[i] for i in keep]

        # Rebuild FAISS index
        model = _get_embedding_model()
        if new_chunks:
            embeddings = model.encode(new_chunks, normalize_embeddings=True)
            vectors = np.array(embeddings, dtype=np.float32)
            new_index = faiss.IndexFlatIP(vectors.shape[1])
            new_index.add(vectors)
        else:
            old_index = faiss.read_index(str(INDEX_PATH))
            new_index = faiss.IndexFlatIP(old_index.d)

        # Persist
        faiss.write_index(new_index, str(INDEX_PATH))
        with open(METADATA_PATH, "w", encoding="utf-8") as f:
            json.dump(new_chunks, f, ensure_ascii=False)
        with open(SOURCES_PATH, "w", encoding="utf-8") as f:
            json.dump(new_sources, f, ensure_ascii=False)
        with open(CHUNK_FILENAMES_PATH, "w", encoding="utf-8") as f:
            json.dump(new_filenames, f, ensure_ascii=False)

        # Remove from upload metadata
        new_meta = [m for m in upload_meta if m.get("filename") != filename]
        _save_upload_metadata(new_meta)

        # Reload in-memory index
        from app.rag.loader import load_index
        load_index()

        logger.info("Deleted document '%s' — index now has %d vectors", filename, new_index.ntotal)

    return True
