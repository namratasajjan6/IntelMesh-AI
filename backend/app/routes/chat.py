"""Chat endpoint — full RAG pipeline (non-streaming + SSE streaming)."""

import json
import logging
import time

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.deps import require_auth
from app.rag.retriever import retrieve
from app.services.gemini_service import generate_answer, stream_answer
from app.services.analysis_service import analyze
from app.services.chat_history import save_exchange, new_session_id

logger = logging.getLogger(__name__)
router = APIRouter()

FALLBACK_RESPONSE = "This information is not available in the manual."
RELEVANCE_THRESHOLD = 0.3


class ChatRequest(BaseModel):
    query: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    query: str
    optimized_query: str
    retrieved_chunks: list[str]
    response_time_ms: float
    analysis: dict | None = None
    session_id: str | None = None


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, username: str = Depends(require_auth)):
    """RAG pipeline: retrieve → generate answer → analyze."""
    start = time.perf_counter()

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    raw_query = request.query.strip()
    session_id = request.session_id or new_session_id()
    optimized = raw_query

    # Step 1: Retrieve relevant chunks
    results = retrieve(raw_query, top_k=5)

    # Step 2: Check relevance — fallback if nothing useful
    relevant = [r for r in results if r["score"] >= RELEVANCE_THRESHOLD]
    chunk_texts = [r["text"] for r in relevant]
    chunk_sources = [r.get("source", "manual") for r in relevant]

    if not chunk_texts:
        elapsed = (time.perf_counter() - start) * 1000
        logger.info("No relevant chunks for query='%s' (%.1fms)", raw_query, elapsed)
        try:
            save_exchange(username, session_id, raw_query, FALLBACK_RESPONSE)
        except Exception:
            pass
        return ChatResponse(
            answer=FALLBACK_RESPONSE,
            query=raw_query,
            optimized_query=optimized,
            retrieved_chunks=[],
            response_time_ms=round(elapsed, 1),
            analysis=None,
            session_id=session_id,
        )

    # Step 3: Generate answer
    try:
        answer = await generate_answer(raw_query, chunk_texts)
    except Exception as e:
        logger.error("Answer generation failed: %s", e)
        raise HTTPException(status_code=503, detail="AI service is temporarily unavailable. Please try again in a moment.")

    # Step 4: Analysis
    analysis = None
    try:
        analysis = await analyze(raw_query, chunk_texts, answer, chunk_sources)
    except Exception as e:
        logger.error("Analysis failed: %s", e)

    elapsed = (time.perf_counter() - start) * 1000

    # Save to history
    try:
        save_exchange(username, session_id, raw_query, answer,
                      meta={"analysis": analysis, "response_time_ms": round(elapsed, 1)})
    except Exception as e:
        logger.error("History save failed: %s", e)

    logger.info("Chat response for query='%s' in %.1fms", raw_query, elapsed)

    return ChatResponse(
        answer=answer,
        query=raw_query,
        optimized_query=optimized,
        retrieved_chunks=chunk_texts,
        response_time_ms=round(elapsed, 1),
        analysis=analysis,
        session_id=session_id,
    )


@router.post("/chat/stream")
async def chat_stream(request: ChatRequest, username: str = Depends(require_auth)):
    """Streaming RAG endpoint — returns Server-Sent Events."""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")

    raw_query = request.query.strip()
    session_id = request.session_id or new_session_id()

    results = retrieve(raw_query, top_k=5)
    relevant = [r for r in results if r["score"] >= RELEVANCE_THRESHOLD]
    chunk_texts = [r["text"] for r in relevant]
    chunk_sources = [r.get("source", "manual") for r in relevant]

    async def event_generator():
        yield f"data: {json.dumps({'type': 'session_id', 'session_id': session_id})}\n\n"

        if not chunk_texts:
            yield f"data: {json.dumps({'type': 'token', 'token': FALLBACK_RESPONSE})}\n\n"
            yield f"data: {json.dumps({'type': 'done', 'sources': [], 'session_id': session_id})}\n\n"
            try:
                save_exchange(username, session_id, raw_query, FALLBACK_RESPONSE)
            except Exception:
                pass
            return

        full_answer = ""
        start = time.perf_counter()
        try:
            async for token in stream_answer(raw_query, chunk_texts):
                full_answer += token
                yield f"data: {json.dumps({'type': 'token', 'token': token})}\n\n"
        except Exception as e:
            logger.error("Streaming failed: %s", e)
            yield f"data: {json.dumps({'type': 'error', 'message': 'AI service unavailable'})}\n\n"
            return

        elapsed = (time.perf_counter() - start) * 1000

        analysis = None
        try:
            analysis = await analyze(raw_query, chunk_texts, full_answer, chunk_sources)
        except Exception as e:
            logger.error("Analysis failed: %s", e)

        try:
            save_exchange(username, session_id, raw_query, full_answer,
                          meta={"analysis": analysis, "response_time_ms": round(elapsed, 1)})
        except Exception as e:
            logger.error("History save failed: %s", e)

        yield f"data: {json.dumps({'type': 'done', 'sources': chunk_texts, 'analysis': analysis, 'response_time_ms': round(elapsed, 1), 'session_id': session_id})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
