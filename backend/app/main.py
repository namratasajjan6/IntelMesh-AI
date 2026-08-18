import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.rag.loader import load_index, get_chunks
from app.rag.updater import get_uploaded_documents
from app.routes.auth import router as auth_router
from app.routes.chat import router as chat_router
from app.routes.upload import router as upload_router
from app.routes.history import router as history_router

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Rate limiter
limiter = Limiter(key_func=get_remote_address)

_startup_time = datetime.now(timezone.utc)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load FAISS index and metadata once at startup."""
    logger.info("Loading FAISS index and chunks...")
    load_index()
    logger.info("Startup complete — ready to serve.")
    yield


app = FastAPI(title="intelMeshAI API", version="0.1.0", lifespan=lifespan)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(upload_router, prefix="/api")
app.include_router(history_router, prefix="/api")


@app.get("/api/health")
def health_check():
    try:
        chunks = get_chunks()
        chunk_count = len(chunks)
    except Exception:
        chunk_count = 0

    try:
        docs = get_uploaded_documents()
        doc_count = len(docs)
    except Exception:
        doc_count = 0

    uptime_seconds = int((datetime.now(timezone.utc) - _startup_time).total_seconds())
    hours, rem = divmod(uptime_seconds, 3600)
    minutes, seconds = divmod(rem, 60)

    return {
        "status": "ok",
        "model": "phi4-mini (Ollama)",
        "chunk_count": chunk_count,
        "uploaded_docs": doc_count,
        "uptime": f"{hours:02d}:{minutes:02d}:{seconds:02d}",
        "version": "0.1.0",
    }
