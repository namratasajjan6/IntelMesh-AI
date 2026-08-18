"""FAISS index and metadata loader — loads once at startup."""

import json
import logging
from pathlib import Path

import faiss
import numpy as np

logger = logging.getLogger(__name__)

# Singleton state
_index: faiss.Index | None = None
_chunks: list[str] = []
_chunk_sources: list[str] = []  # "manual" or "user_upload" per chunk

# Paths (configurable via env in the future)
DATA_DIR = Path(__file__).resolve().parent.parent.parent / "data"
INDEX_PATH = DATA_DIR / "faiss_index.bin"
METADATA_PATH = DATA_DIR / "chunks.json"
SOURCES_PATH = DATA_DIR / "chunk_sources.json"


def load_index() -> None:
    """Load the precomputed FAISS index and text chunks from disk."""
    global _index, _chunks, _chunk_sources

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        logger.warning("FAISS index or chunks not found at %s — RAG disabled until data is provided", DATA_DIR)
        return

    _index = faiss.read_index(str(INDEX_PATH))
    logger.info("FAISS index loaded — %d vectors, dimension %d", _index.ntotal, _index.d)

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        _chunks = json.load(f)
    logger.info("Loaded %d text chunks", len(_chunks))

    # Load source labels (manual vs user_upload) if available
    if SOURCES_PATH.exists():
        with open(SOURCES_PATH, "r", encoding="utf-8") as f:
            _chunk_sources = json.load(f)
    else:
        # Default: everything existing is from the original manual
        _chunk_sources = ["manual"] * len(_chunks)


def get_index() -> faiss.Index:
    if _index is None:
        raise RuntimeError("FAISS index not loaded. Call load_index() first.")
    return _index


def get_chunks() -> list[str]:
    if not _chunks:
        raise RuntimeError("Chunks not loaded. Call load_index() first.")
    return _chunks


def get_chunk_sources() -> list[str]:
    return _chunk_sources
