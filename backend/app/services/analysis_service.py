"""Product Analysis Agent — evaluates query/response quality."""

import json
import logging

import httpx

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "phi4-mini"


async def analyze(query: str, context_chunks: list[str], answer: str, chunk_sources: list[str] | None = None) -> dict:
    """
    Analyze the RAG interaction and return structured quality metrics.

    Returns:
        dict with keys: query_type, context_quality, answer_quality,
                        missing_information, suggestions
    """
    context_block = "\n\n---\n\n".join(context_chunks) if context_chunks else "(no context retrieved)"

    source_info = ""
    if chunk_sources:
        manual_count = sum(1 for s in chunk_sources if s == "manual")
        upload_count = sum(1 for s in chunk_sources if s == "user_upload")
        source_info = (
            f"\n\nSource breakdown: {manual_count} chunk(s) from original manual, "
            f"{upload_count} chunk(s) from user-uploaded documents."
        )

    prompt = (
        "You are a product quality analysis agent. Analyze the following RAG interaction "
        "and return a JSON object (no markdown fences) with these exact keys:\n\n"
        "- query_type: one of 'usage', 'troubleshooting', 'error', 'general'\n"
        "- context_quality: one of 'Good', 'Moderate', 'Poor'\n"
        "- answer_quality: one of 'Good', 'Moderate', 'Poor'\n"
        "- source_type: one of 'manual_only', 'upload_only', 'mixed', 'none'\n"
        "- upload_usefulness: one of 'High', 'Moderate', 'Low', 'N/A'\n"
        "- missing_information: string describing any gaps\n"
        "- suggestions: array of strings with improvement recommendations\n\n"
        f"User Query: {query}\n\n"
        f"Retrieved Context:\n{context_block}\n\n"
        f"Generated Answer:\n{answer}"
        f"{source_info}"
    )

    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": [{"role": "user", "content": prompt}], "stream": False},
        )
        response.raise_for_status()
        raw = response.json()["message"]["content"].strip()

    try:
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("Failed to parse analysis JSON: %s", raw)
        return {
            "query_type": "general",
            "context_quality": "Unknown",
            "answer_quality": "Unknown",
            "missing_information": "Analysis parsing failed",
            "suggestions": ["Retry analysis"],
        }
    """
    Analyze the RAG interaction and return structured quality metrics.

    Returns:
        dict with keys: query_type, context_quality, answer_quality,
                        missing_information, suggestions
    """
    context_block = "\n\n---\n\n".join(context_chunks) if context_chunks else "(no context retrieved)"

    # Build source summary for the agent
    source_info = ""
    if chunk_sources:
        manual_count = sum(1 for s in chunk_sources if s == "manual")
        upload_count = sum(1 for s in chunk_sources if s == "user_upload")
        source_info = (
            f"\n\nSource breakdown: {manual_count} chunk(s) from original manual, "
            f"{upload_count} chunk(s) from user-uploaded documents."
        )

    prompt = (
        "You are a product quality analysis agent. Analyze the following RAG interaction "
        "and return a JSON object (no markdown fences) with these exact keys:\n\n"
        "- query_type: one of 'usage', 'troubleshooting', 'error', 'general'\n"
        "- context_quality: one of 'Good', 'Moderate', 'Poor'\n"
        "- answer_quality: one of 'Good', 'Moderate', 'Poor'\n"
        "- source_type: one of 'manual_only', 'upload_only', 'mixed', 'none'\n"
        "- upload_usefulness: one of 'High', 'Moderate', 'Low', 'N/A'\n"
        "- missing_information: string describing any gaps\n"
        "- suggestions: array of strings with improvement recommendations\n\n"
        f"User Query: {query}\n\n"
        f"Retrieved Context:\n{context_block}\n\n"
        f"Generated Answer:\n{answer}"
        f"{source_info}"
    )

    raw = _call([{"role": "user", "content": prompt}])

    try:
        # Strip markdown code fences if present
        if raw.startswith("```"):
            raw = raw.split("\n", 1)[1].rsplit("```", 1)[0]
        return json.loads(raw)
    except json.JSONDecodeError:
        logger.warning("Failed to parse analysis JSON: %s", raw)
        return {
            "query_type": "general",
            "context_quality": "Unknown",
            "answer_quality": "Unknown",
            "missing_information": "Analysis parsing failed",
            "suggestions": ["Retry analysis"],
        }
