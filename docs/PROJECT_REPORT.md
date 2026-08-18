# IntelMesh AI — Project Report
## AI-Powered Retrieval-Augmented Generation (RAG) Chatbot for Machine Manuals

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Objectives](#3-objectives)
4. [System Architecture](#4-system-architecture)
5. [Technology Stack](#5-technology-stack)
6. [Core Features](#6-core-features)
7. [RAG Pipeline — How It Works](#7-rag-pipeline--how-it-works)
8. [Backend — API Design](#8-backend--api-design)
9. [Frontend — UI Design](#9-frontend--ui-design)
10. [AI & LLM Integration](#10-ai--llm-integration)
11. [Security Implementation](#11-security-implementation)
12. [Data Flow Diagrams](#12-data-flow-diagrams)
13. [Key Implementation Highlights](#13-key-implementation-highlights)
14. [Results & Demo Scenarios](#14-results--demo-scenarios)
15. [Challenges & Solutions](#15-challenges--solutions)
16. [Future Scope](#16-future-scope)
17. [Team & Acknowledgements](#17-team--acknowledgements)

---

## 1. Project Overview

**IntelMesh AI** is a full-stack, locally-hosted AI chatbot application that allows users to interactively query machine manuals and technical documents using natural language. It runs 100% offline using a local Large Language Model (LLM), making it suitable for industrial environments where internet access or cloud services may not be available.

- **Type**: Retrieval-Augmented Generation (RAG) Chatbot
- **Domain**: Industrial/Technical Document Q&A
- **Deployment**: Fully local — no cloud dependency, no API costs
- **Use Case**: Technicians and operators can ask questions like *"How do I reset error code E05?"* and get instant, context-grounded answers from the machine manual.

---

## 2. Problem Statement

Industrial equipment manuals are large, complex PDF documents — often hundreds of pages. Technicians face a common challenge:

> "I need to find the answer to a specific problem quickly, but searching a 400-page PDF takes too long."

**Existing approaches fail because:**
- Keyword search returns too many irrelevant results
- Manuals are written in technical jargon requiring expertise to navigate
- Cloud-based AI solutions raise data privacy and connectivity concerns
- No existing tool allows uploading new documents to extend the knowledge base on the fly

---

## 3. Objectives

| # | Objective |
|---|-----------|
| 1 | Build a conversational AI interface that answers questions from machine manuals |
| 2 | Use RAG (Retrieval-Augmented Generation) to ground answers in real document content |
| 3 | Run entirely locally with no internet/API dependencies |
| 4 | Allow users to upload additional PDF documents to extend the knowledge base |
| 5 | Implement streaming responses for real-time answer generation |
| 6 | Provide source citations so users can verify answers |
| 7 | Maintain conversation history per user session |
| 8 | Secure access with JWT-based authentication |
| 9 | Provide a health dashboard with system analytics |
| 10 | Support mobile-responsive UI with dark/light theme |

---

## 4. System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     USER BROWSER                        │
│              Angular 21 Frontend (port 4200)            │
│  Landing → Login → Chat ← → Upload ← → Dashboard       │
└─────────────────────┬───────────────────────────────────┘
                      │  HTTP / SSE (Server-Sent Events)
                      ▼
┌─────────────────────────────────────────────────────────┐
│              FastAPI Backend (port 8000)                │
│                                                         │
│  ┌───────────┐  ┌───────────┐  ┌──────────────────┐   │
│  │ Auth Layer│  │ RAG Engine│  │  Analysis Agent  │   │
│  │  (JWT)    │  │  (FAISS)  │  │  (Ollama LLM)   │   │
│  └───────────┘  └─────┬─────┘  └──────────────────┘   │
│                        │                                │
│  ┌─────────────────────▼──────────────────────────┐    │
│  │            Vector Store (FAISS)                 │    │
│  │  82+ pre-embedded manual chunks                │    │
│  │  + dynamically added user-uploaded doc chunks  │    │
│  │  Embedding model: all-MiniLM-L6-v2 (384-dim)  │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
                      │
                      ▼
┌─────────────────────────────────────────────────────────┐
│              Ollama Local LLM Server (port 11434)       │
│              Model: phi4-mini (Microsoft)               │
│              Runs 100% on local hardware (CPU/GPU)      │
└─────────────────────────────────────────────────────────┘
```

### Component Breakdown

| Component | Technology | Purpose |
|-----------|------------|---------|
| Frontend | Angular 21 + PrimeNG 21 | UI — chat, upload, dashboard |
| Backend API | FastAPI (Python) | REST API + SSE streaming |
| Vector Store | FAISS (Facebook AI) | Semantic similarity search |
| Embeddings | sentence-transformers / all-MiniLM-L6-v2 | Text → vector conversion |
| LLM | Ollama + phi4-mini | Answer generation |
| Auth | JWT + passlib (PBKDF2) | Secure access control |
| Rate Limiting | SlowAPI | API abuse protection |
| Persistence | JSON files + FAISS .bin | User data, chat history |

---

## 5. Technology Stack

### Backend
| Technology | Version | Role |
|------------|---------|------|
| Python | 3.10+ | Core language |
| FastAPI | ≥0.115 | REST API framework |
| Uvicorn | ≥0.32 | ASGI server |
| FAISS-CPU | ≥1.9 | Vector similarity search |
| sentence-transformers | ≥3.0 | Text embedding model |
| httpx | ≥0.27 | Async HTTP client for Ollama |
| PyJWT + passlib | latest | JWT auth + password hashing |
| SlowAPI | ≥0.1.9 | Rate limiting middleware |
| PyPDF | ≥4.0 | PDF text extraction |
| Pydantic | ≥2.0 | Request/response validation |
| python-dotenv | ≥1.0 | Environment config |

### Frontend
| Technology | Version | Role |
|------------|---------|------|
| Angular | 21 | SPA framework |
| TypeScript | 5.x | Type-safe UI code |
| PrimeNG | 21 (Aura theme) | UI component library |
| SCSS | — | Custom styling |
| RxJS | — | Reactive streams |
| Angular Router | — | Client-side routing |

### AI / ML
| Technology | Role |
|------------|------|
| Ollama | Local LLM inference server |
| phi4-mini (Microsoft) | LLM for answer generation & analysis |
| all-MiniLM-L6-v2 | Sentence embedding model (384 dimensions) |

---

## 6. Core Features

### Feature 1 — Conversational RAG Chat
Users type natural language questions. The system retrieves the most relevant chunks from the machine manual using semantic search, then uses the LLM to generate a grounded, step-by-step answer. The LLM is instructed **never to hallucinate** — if the answer isn't in the context, it explicitly says so.

### Feature 2 — Real-Time Streaming Responses
Instead of waiting for the full answer, tokens stream to the UI character by character using **Server-Sent Events (SSE)**. A blinking cursor `▍` shows the AI is typing. This gives an immediate, interactive feel.

### Feature 3 — Source Citations
Every answer shows which document chunks were used. Users can expand a **"Sources (N)"** panel to read the exact text that the AI based its answer on — promoting transparency and trust.

### Feature 4 — Document Upload & Knowledge Extension
Users can upload their own PDF documents. The system:
1. Extracts text from the PDF
2. Splits it into chunks
3. Embeds each chunk using the MiniLM model
4. Adds the new vectors to the FAISS index in real time
5. Future queries automatically include the new document's content

Users can also **delete uploaded documents**, which triggers a full FAISS index rebuild excluding the deleted document's chunks.

### Feature 5 — Chat History
Every conversation is saved per user. Users can:
- Browse past sessions in a sidebar
- Click any session to reload and continue it
- Delete sessions they no longer need

### Feature 6 — User Registration & Authentication
- JWT-based authentication with 24-hour token expiry
- User registration with validation (username: 3+ chars alphanumeric, password: 6+ chars)
- Passwords hashed with PBKDF2-SHA256 (never stored in plain text)
- Protected routes — unauthenticated users are redirected to login
- Default admin account seeded on first run (admin / admin123)

### Feature 7 — AI Quality Analysis
After every response, an analysis agent (also powered by phi4-mini) evaluates:
- **Query type**: usage / troubleshooting / error / general
- **Context quality**: Good / Moderate / Poor
- **Answer quality**: Good / Moderate / Poor
- **Source type**: manual_only / upload_only / mixed / none
- **Missing information**: what the manual lacks
- **Suggestions**: recommendations for improvement

### Feature 8 — Health Dashboard
A real-time dashboard shows:
- System status (online/offline)
- Total knowledge chunks in the vector store
- Number of uploaded documents
- Backend uptime
- AI model information
- Usage analytics (session count, total questions, recent sessions)

### Feature 9 — Rate Limiting
SlowAPI middleware protects the API from abuse by limiting the number of requests per IP address.

### Feature 10 — Dark / Light Theme with Persistence
Users can toggle between dark and light mode. The preference is saved to `localStorage` and restored on every visit.

### Feature 11 — Mobile Responsive Design
The entire application is fully responsive:
- Chat sidebar collapses on mobile, accessible via hamburger menu
- Dashboard cards reflow to 2-column grid on small screens
- Touch-friendly button sizes and spacing

---

## 7. RAG Pipeline — How It Works

The Retrieval-Augmented Generation pipeline is the core of IntelMesh AI. Here is the step-by-step flow:

```
User Question
     │
     ▼
┌──────────────────────────────────────────────┐
│  STEP 1: EMBEDDING                           │
│  Convert question text → 384-dim vector      │
│  Model: all-MiniLM-L6-v2                     │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│  STEP 2: RETRIEVAL                           │
│  Search FAISS index for top-5 nearest        │
│  chunk vectors (cosine similarity)           │
│  Filter: only keep chunks with score ≥ 0.30  │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│  STEP 3: CONTEXT ASSEMBLY                   │
│  Join retrieved text chunks with separators  │
│  Track source labels (manual / user_upload)  │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│  STEP 4: LLM GENERATION                     │
│  Send system prompt + context + question     │
│  to Ollama phi4-mini via async HTTP          │
│  Receive streamed tokens via SSE             │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│  STEP 5: ANALYSIS                           │
│  Second LLM call evaluates quality of the   │
│  retrieved context and generated answer      │
└──────────────────┬───────────────────────────┘
                   │
                   ▼
┌──────────────────────────────────────────────┐
│  STEP 6: PERSIST + RESPOND                  │
│  Save exchange to chat_history.json          │
│  Stream answer + sources + analysis to UI   │
└──────────────────────────────────────────────┘
```

### FAISS Index Details
- **Index type**: Flat L2 (exact nearest-neighbour search)
- **Vector dimensions**: 384
- **Initial vectors**: 82 (from pre-processed machine manual)
- **Dynamic growth**: New vectors added when users upload PDFs
- **Persistence**: `backend/data/faiss_index.bin` (binary format)

### Relevance Threshold
If no retrieved chunk has a relevance score ≥ 0.30, the system returns a hardcoded fallback:
> *"This information is not available in the manual."*

This prevents the LLM from making up answers.

---

## 8. Backend — API Design

Base URL: `http://localhost:8000/api`

### Authentication Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/login` | Log in, receive JWT token |
| POST | `/auth/register` | Register new user account |

### Chat Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/chat` | Non-streaming RAG Q&A |
| POST | `/chat/stream` | SSE streaming RAG Q&A |

#### SSE Stream Event Types
```json
{ "type": "session_id", "session_id": "uuid" }
{ "type": "token", "token": "word" }
{ "type": "done", "sources": [...], "analysis": {...}, "response_time_ms": 1234 }
{ "type": "error", "message": "..." }
```

### Upload Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/uploads` | List all uploaded documents |
| POST | `/uploads` | Upload a new PDF |
| DELETE | `/uploads/{filename}` | Delete a document (rebuilds FAISS) |

### History Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/history` | List all sessions for current user |
| GET | `/history/{session_id}` | Get all messages in a session |
| DELETE | `/history/{session_id}` | Delete a session |

### Health Endpoint

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | System status, model, chunk count, uptime |

```json
{
  "status": "ok",
  "model": "phi4-mini",
  "chunk_count": 82,
  "uploaded_docs": 3,
  "uptime": "02:14:35",
  "version": "0.1.0"
}
```

---

## 9. Frontend — UI Design

### Application Routes

| Route | Component | Auth Required |
|-------|-----------|---------------|
| `/` | LandingComponent | No |
| `/login` | LoginComponent | No |
| `/chat` | ChatComponent | ✓ Yes |
| `/upload` | UploadComponent | ✓ Yes |
| `/dashboard` | DashboardComponent | ✓ Yes |

### Page Descriptions

#### Landing Page (`/`)
- Marketing-style intro page with feature highlights
- "Get Started" CTA button navigates to login

#### Login Page (`/login`)
- Username + password form with JWT authentication
- "Create Account" modal for new user registration
- Animated modal with backdrop blur, slide-up animation
- Validation: username ≥3 chars, password ≥6 chars

#### Chat Page (`/chat`)
- **Collapsible History Sidebar** (hamburger button opens/closes)
  - Lists all past sessions with title + date + exchange count
  - Click session to reload it; trash icon to delete
  - "New Chat" button starts a fresh session
- **Chat Interface**
  - Streaming response with blinking cursor animation
  - Message timestamps
  - "Sources (N)" toggle button — expands to show raw retrieved chunks
  - "View details" for AI quality analysis panel
  - Auto-scroll to latest message
- **Header**: Brand logo, nav links (Chat, Upload, Dashboard), theme toggle, logout

#### Upload Page (`/upload`)
- Drag-and-drop or click-to-browse PDF uploader
- Progress indicator during upload
- Uploaded documents table with filename, date, size
- Delete button per document with confirmation

#### Dashboard Page (`/dashboard`)
- 4 stat cards: System Status, Knowledge Chunks, Uploaded Docs, Uptime
- Model information section (name, type, embedding info)
- Usage analytics: total sessions, total questions, list of recent 5 sessions

---

## 10. AI & LLM Integration

### Ollama + phi4-mini

**Ollama** is an open-source tool that runs LLMs locally. IntelMesh AI uses:

- **Model**: `phi4-mini` by Microsoft — a compact, efficient model suitable for CPU inference
- **Endpoint**: `http://localhost:11434/api/chat`
- **Communication**: Async HTTP via `httpx.AsyncClient` (non-blocking)

#### System Prompt Design
```
You are a machine manual assistant.
Answer ONLY using the provided context.
Do NOT hallucinate.
If the answer is not found, say:
'This information is not available in the manual.'
Explain clearly in simple steps.
```

This strict prompt prevents the model from inventing information, which is critical for safety-sensitive industrial use cases.

### Embedding Model

- **Model**: `all-MiniLM-L6-v2` from sentence-transformers (HuggingFace)
- **Output**: 384-dimensional dense vectors
- **Loaded once** at startup, reused for all queries and uploads
- **Runs locally** — no internet required

### Dual-LLM Pattern
IntelMesh AI runs **two LLM calls per query**:
1. **Generation call** — produces the answer (streamed)
2. **Analysis call** — evaluates the quality of the retrieval and response (runs concurrently)

This is an example of an **agentic pattern** where a second AI agent critiques the first agent's output.

---

## 11. Security Implementation

| Security Control | Implementation |
|-----------------|----------------|
| Authentication | JWT (PyJWT), 24h expiry, Bearer token |
| Password storage | PBKDF2-SHA256 via passlib (never plain text) |
| Authorization | `require_auth` dependency on all protected routes |
| Route protection | Angular `authGuard` on all authenticated pages |
| Rate limiting | SlowAPI per-IP rate limiter |
| CORS | Strict origin whitelist (`http://localhost:4200` only) |
| Input validation | Pydantic models validate all request bodies |
| Username rules | 3+ chars, alphanumeric + underscore only |
| File upload | Only PDF files accepted, content-type checked |

**OWASP Top 10 Mitigations:**
- **A01 (Broken Access Control)**: JWT on all API routes + Angular route guards
- **A02 (Cryptographic Failures)**: PBKDF2 password hashing, JWT signing
- **A03 (Injection)**: No SQL used; FAISS/JSON storage not vulnerable to SQL injection
- **A05 (Security Misconfiguration)**: CORS locked to localhost:4200
- **A07 (Auth Failures)**: Proper token validation, no session fixation

---

## 12. Data Flow Diagrams

### User Login Flow
```
User → POST /api/auth/login → Validate credentials
     ← JWT token (24h expiry)
User stores token in localStorage
All subsequent requests: Authorization: Bearer <token>
```

### Document Upload Flow
```
User selects PDF → POST /api/uploads (multipart)
Backend extracts text (PyPDF)
→ Split into chunks (~500 chars, overlap 100)
→ Embed each chunk (all-MiniLM-L6-v2)
→ Append to FAISS index (thread-safe lock)
→ Update chunk_filenames.json (track which doc owns which chunk)
→ Update upload_metadata.json
Backend responds with upload summary
Frontend refreshes document list
```

### Chat Query Flow (Streaming)
```
User types question → POST /api/chat/stream
Backend:
  1. Embed query vector
  2. FAISS search → top-5 chunks (score ≥ 0.30)
  3. Build prompt (system + context + question)
  4. POST to Ollama (stream=true)
  5. SSE: { type: "session_id" }
  6. SSE: { type: "token", token: "..." }  ← repeated per word
  7. Analysis call (concurrent)
  8. SSE: { type: "done", sources, analysis, time_ms }
  9. Save to chat_history.json

Frontend:
  ReadableStream from fetch API
  Parse each SSE line
  Append tokens to message in real time
  Show sources + analysis on "done"
```

### Document Delete Flow
```
User clicks delete → DELETE /api/uploads/{filename}
Backend:
  1. Load all chunks + chunk_filenames + sources + FAISS vectors
  2. Filter out chunks belonging to this filename
  3. Rebuild FAISS index from scratch with remaining chunks
  4. Persist new index, chunks.json, sources.json, chunk_filenames.json
  5. Update upload_metadata.json (remove entry)
  6. Reload in-memory index singleton
Frontend refreshes document list
```

---

## 13. Key Implementation Highlights

### 1. Async-First Backend
Every I/O operation is async:
- LLM calls: `async with httpx.AsyncClient`
- FAISS search: runs in thread pool via FastAPI's async executor
- Chat history writes: async file I/O

This ensures the backend can handle concurrent users without blocking.

### 2. SSE Streaming with Angular
The Angular frontend uses the native **Fetch API** (not Angular's HttpClient) to consume SSE streams:
```typescript
const response = await fetch('/api/chat/stream', { method: 'POST', ... });
const reader = response.body.getReader();
// Reads chunks, splits by \n\n, parses JSON events
```
This gives true token-by-token streaming to the UI.

### 3. Thread-Safe FAISS Updates
All FAISS index writes use a `threading.Lock()` to prevent race conditions when multiple users upload documents simultaneously.

### 4. Zero-Hallucination Design
The system uses a **relevance threshold** (score ≥ 0.30) and a **strict system prompt**. If no relevant chunks are found, the LLM never sees the context — the system returns a static fallback message without invoking the LLM at all.

### 5. Session-Based Chat History
Chat history is organized as:
```
backend/data/chat_history.json
{
  "admin": {
    "session-uuid-1": {
      "title": "First user message...",
      "messages": [...],
      "created_at": "2026-05-02T..."
    }
  }
}
```

---

## 14. Results & Demo Scenarios

### Demo Scenario 1 — Basic Manual Query
- **Input**: "How do I reset error code E05?"
- **Expected**: Step-by-step instructions from the manual, with source chunks visible
- **Demonstrates**: Core RAG pipeline, source citations

### Demo Scenario 2 — Streaming Response
- **Input**: Long technical question
- **Expected**: Answer streams word-by-word with blinking cursor
- **Demonstrates**: SSE streaming, async architecture

### Demo Scenario 3 — Upload & Query New Doc
- Upload a new PDF (e.g., maintenance schedule)
- Ask a question from that document
- **Expected**: Answer cites the newly uploaded document
- **Demonstrates**: Dynamic knowledge base extension

### Demo Scenario 4 — Fallback Handling
- **Input**: "What is the weather today?"
- **Expected**: "This information is not available in the manual."
- **Demonstrates**: Anti-hallucination design

### Demo Scenario 5 — User Registration
- Click "Create Account" on login page
- Register new user
- **Expected**: Redirect to chat, full access
- **Demonstrates**: Auth flow, JWT

### Demo Scenario 6 — Dashboard Analytics
- Navigate to `/dashboard`
- **Expected**: Shows uptime, chunk count, model info, recent sessions
- **Demonstrates**: Health monitoring, analytics

---

## 15. Challenges & Solutions

| Challenge | Solution |
|-----------|----------|
| Cloud LLM quota exhausted (Gemini API) | Migrated to local Ollama + phi4-mini — zero cost, zero internet |
| Synchronous HTTP blocking the async FastAPI event loop | Replaced `requests` with `httpx.AsyncClient` throughout |
| FAISS index corruption on concurrent uploads | Added `threading.Lock()` around all index write operations |
| Modal dialog clipped by parent's `overflow: hidden` | Changed to `overflow: clip` — clips visually but doesn't create containing block for `position: fixed` children |
| Full-width button inside PrimeNG p-button component | Used `::ng-deep button.p-button { width: 100% !important }` to pierce component encapsulation |
| Streaming response parsing in Angular | Used native Fetch API + `ReadableStream` with `TextDecoder` instead of Angular HttpClient (which buffers responses) |
| Deleted document chunks persisting in FAISS | Implemented `chunk_filenames.json` to track which chunk belongs to which file, enabling precise rebuilds |
| Desktop icon for easy launch | Created a `.bat` launcher + generated custom `.ico` programmatically using `System.Drawing` in PowerShell |

---

## 16. Future Scope

| Enhancement | Description |
|-------------|-------------|
| Multi-user isolation | Separate FAISS partitions or namespaces per user |
| GPU acceleration | Switch from `faiss-cpu` to `faiss-gpu` for faster search |
| More LLM models | Allow user to choose from available Ollama models |
| Table/image extraction | Use `pdfplumber` or `pypdfium2` to extract structured data from PDFs |
| Reranking | Add a cross-encoder reranker after FAISS retrieval for higher precision |
| Export chat | Allow exporting chat history as PDF or Markdown |
| Web deployment | Dockerize backend + frontend; deploy to internal server |
| Voice input | Web Speech API integration for hands-free queries |
| Multi-language | Support non-English manuals with multilingual embeddings |
| Fine-tuning | Fine-tune phi4-mini on domain-specific data for higher accuracy |

---

## 17. Team & Acknowledgements

### Project Built With
- **FastAPI** — Sebastián Ramírez (tiangolo)
- **FAISS** — Facebook AI Research
- **sentence-transformers** — UKP Lab, TU Darmstadt
- **Ollama** — Ollama Inc.
- **phi4-mini** — Microsoft Research
- **Angular** — Google
- **PrimeNG** — PrimeTek

### Academic Context
This project was developed as a college final project demonstrating:
- Full-stack web development (Angular + FastAPI)
- Machine Learning integration (NLP, embeddings, vector search)
- Local AI deployment (Ollama)
- Software engineering practices (async architecture, security, testing)

---

## Appendix A — Project File Structure

```
intelMeshAI/
├── backend/
│   ├── requirements.txt          # Python dependencies
│   └── app/
│       ├── main.py               # FastAPI app, CORS, rate limiting, health
│       ├── auth.py               # JWT utils, user store, registration
│       ├── deps.py               # require_auth dependency
│       ├── rag/
│       │   ├── loader.py         # FAISS index loader (singleton)
│       │   ├── retriever.py      # Semantic search, embedding model
│       │   └── updater.py        # Thread-safe index updates + delete
│       ├── routes/
│       │   ├── auth.py           # /api/auth/login, /api/auth/register
│       │   ├── chat.py           # /api/chat, /api/chat/stream (SSE)
│       │   ├── upload.py         # /api/uploads (CRUD)
│       │   └── history.py        # /api/history (CRUD)
│       └── services/
│           ├── gemini_service.py # Ollama phi4-mini integration (renamed)
│           ├── analysis_service.py # RAG quality analysis agent
│           └── chat_history.py   # Session persistence
│   └── data/
│       ├── faiss_index.bin       # Binary FAISS vector index
│       ├── chunks.json           # Text chunks array
│       ├── chunk_sources.json    # Source label per chunk
│       ├── chunk_filenames.json  # Filename per chunk (for delete)
│       ├── upload_metadata.json  # Uploaded doc metadata
│       ├── chat_history.json     # All users' chat sessions
│       └── users.json            # User accounts (hashed passwords)
├── frontend/
│   └── src/app/
│       ├── app.routes.ts         # Routing configuration
│       ├── landing/              # Landing page
│       ├── login/                # Login + register modal
│       ├── chat/                 # Chat UI + history sidebar
│       ├── upload/               # Document upload + management
│       ├── dashboard/            # Health + analytics dashboard
│       ├── services/
│       │   ├── auth.service.ts   # JWT auth service
│       │   ├── chat.service.ts   # Chat API + SSE streaming
│       │   ├── history.service.ts # Chat history API
│       │   ├── upload.service.ts  # Upload/delete API
│       │   └── theme.service.ts   # Dark/light theme persistence
│       └── guards/
│           └── auth.guard.ts     # Route protection guard
├── intelmesh.ico                 # Custom app icon
├── start-intelmesh.bat           # One-click launch script
└── docs/
    └── PROJECT_REPORT.md         # This document
```

## Appendix B — Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 20+
- Ollama installed and running (`ollama serve`)
- phi4-mini pulled (`ollama pull phi4-mini`)

### First-Time Setup
```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### Running the App
Double-click **IntelMesh AI** on the Desktop, or:
```bash
# Terminal 1 — Backend
cd backend
python -m uvicorn app.main:app --reload --port 8000

# Terminal 2 — Frontend
cd frontend
npx ng serve
```

Open `http://localhost:4200` — Login with `admin` / `admin123`.

---

*Document generated: May 2, 2026 | IntelMesh AI v0.1.0*
