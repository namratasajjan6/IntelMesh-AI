"""Similarity search against the loaded FAISS index."""

import numpy as np
from sentence_transformers import SentenceTransformer

from app.rag.loader import get_index, get_chunks, get_chunk_sources

# Load embedding model once
_model: SentenceTransformer | None = None


def _get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")
    return _model


def retrieve(query: str, top_k: int = 5) -> list[dict]:
    """
    Embed the query and return the top_k most relevant chunks.

    Returns a list of dicts: [{"text": str, "score": float}, ...]
    """
    model = _get_model()
    query_embedding = model.encode([query], normalize_embeddings=True)
    query_vector = np.array(query_embedding, dtype=np.float32)

    index = get_index()
    distances, indices = index.search(query_vector, top_k)

    chunks = get_chunks()
    sources = get_chunk_sources()
    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx == -1:
            continue
        source = sources[idx] if idx < len(sources) else "manual"
        results.append({"text": chunks[idx], "score": float(dist), "source": source})

    return results
