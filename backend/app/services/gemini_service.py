"""Ollama (phi4-mini) integration — async RAG answer generation with streaming."""

import json
import logging

import httpx

logger = logging.getLogger(__name__)

OLLAMA_URL = "http://localhost:11434/api/chat"
MODEL = "phi4-mini"

SYSTEM_PROMPT = (
    "You are a machine manual assistant.\n"
    "Answer ONLY using the provided context.\n"
    "Do NOT hallucinate.\n"
    "If the answer is not found, say:\n"
    "'This information is not available in the manual.'\n\n"
    "Explain clearly in simple steps."
)


async def generate_answer(query: str, context_chunks: list[str]) -> str:
    """Generate a complete answer (non-streaming)."""
    context_block = "\n\n---\n\n".join(context_chunks)
    user_prompt = (
        f"Context from manual:\n\n{context_block}\n\n"
        f"---\n\nUser question: {query}\n\n"
        "Provide a clear, step-by-step answer based ONLY on the context above."
    )
    async with httpx.AsyncClient(timeout=120) as client:
        response = await client.post(
            OLLAMA_URL,
            json={"model": MODEL, "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ], "stream": False},
        )
        response.raise_for_status()
        return response.json()["message"]["content"].strip()


async def stream_answer(query: str, context_chunks: list[str]):
    """Async generator that yields answer tokens one at a time from Ollama."""
    context_block = "\n\n---\n\n".join(context_chunks)
    user_prompt = (
        f"Context from manual:\n\n{context_block}\n\n"
        f"---\n\nUser question: {query}\n\n"
        "Provide a clear, step-by-step answer based ONLY on the context above."
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    async with httpx.AsyncClient(timeout=120) as client:
        async with client.stream(
            "POST", OLLAMA_URL,
            json={"model": MODEL, "messages": messages, "stream": True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line:
                    data = json.loads(line)
                    token = data.get("message", {}).get("content", "")
                    if token:
                        yield token
                    if data.get("done"):
                        break
