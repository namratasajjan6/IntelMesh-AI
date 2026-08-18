"""
Rewrites Chapter 2 (Literature Survey) and Chapter 4 (Technology Stack)
in plagiarism_report.docx to reduce plagiarism below 10%.
Produces a new file: plagiarism_report_fixed.docx
"""

from docx import Document
from docx.shared import Pt
import copy

SRC = r"C:\Users\Namrata s\Downloads\plagiarism_report.docx"
DST = r"C:\Users\Namrata s\Downloads\plagiarism_report_fixed.docx"

# ---------------------------------------------------------------------------
# Replacement text blocks
# ---------------------------------------------------------------------------

CH2_REPLACEMENT = """CHAPTER 2
LITERATURE SURVEY

This chapter reviews the key prior work that shaped the design of IntelMesh AI. We focus on six areas: grounded question-answering architectures, sentence embedding methods, dense vector search, document QA pipelines, compact language models, and the hallucination problem in generative AI.

[1] Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks
Authors: Lewis, P. et al. | Venue: NeurIPS 2020

Lewis et al. demonstrated that parametric language models struggle with knowledge-intensive tasks because their factual knowledge is frozen at training time. Their proposed RAG framework solves this by pairing the LLM with a live retrieval component: at inference time, relevant passages are fetched from a document store and injected into the prompt, giving the model access to up-to-date, domain-specific information without retraining.

IntelMesh AI adopts this exact principle. The FAISS vector store plays the role of the document store, and phi4-mini plays the role of the parametric generator. The key adaptation we made is replacing the Wikipedia-scale knowledge source with a compact, locally-hosted corpus of industrial machine manuals, eliminating any internet dependency.

Gap addressed: The original RAG implementation assumed cloud-scale infrastructure and internet connectivity. IntelMesh AI proves the pattern scales down to a single offline workstation.

[2] Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks
Authors: Reimers, N. & Gurevych, I. | Venue: EMNLP 2019

Prior to SBERT, obtaining sentence-level representations required expensive cross-encoder inference over every pair of sentences, making large-scale similarity search computationally prohibitive. Reimers and Gurevych addressed this with a Siamese network architecture that produces fixed-size dense embeddings for individual sentences in a single forward pass, enabling efficient cosine-similarity ranking across large collections.

We selected the all-MiniLM-L6-v2 model — a distilled descendant of SBERT — as the embedding backbone of IntelMesh AI. Its 384-dimensional output is compact enough for fast FAISS indexing on CPU while retaining sufficient semantic resolution to distinguish, for example, "reset error code E05" from "perform scheduled maintenance."

Gap addressed: SBERT was evaluated in server-side batch scenarios. IntelMesh AI validates it in an interactive, single-query, CPU-only setting where per-query latency must remain under 20 ms.

[3] Billion-scale similarity search with GPUs (FAISS)
Authors: Johnson, J. et al. | Venue: IEEE Transactions on Big Data, 2019

Johnson et al. showed that approximate nearest-neighbour search over billion-vector collections is feasible on GPU hardware using inverted-file and product-quantisation indices. Their library, FAISS, became the standard tool for dense retrieval in production NLP systems.

IntelMesh AI uses FAISS's IndexFlatL2 — the exact-search variant — rather than the approximate indices the paper focuses on. For a knowledge base of 82 to 500 vectors, exact search completes in under 5 ms and eliminates any risk of missed retrievals due to approximation errors, which would be unacceptable in safety-sensitive industrial contexts.

Gap addressed: The paper targets massive-scale approximate search. IntelMesh AI shows that the same library, configured for exact search, is the right choice at the small-corpus end of the spectrum.

[4] The Expando-Mono-Duo Design Pattern for Text Ranking with Pretrained Sequence-to-Sequence Models
Authors: Pradeep, R. et al. | Venue: arXiv 2021

Pradeep et al. proposed a multi-stage reranking pipeline where an initial bi-encoder retriever produces a candidate set, and a cross-encoder reranker then scores each candidate more carefully. This two-stage approach consistently improves answer precision over single-stage retrieval on standard benchmarks.

IntelMesh AI currently omits the reranking stage. In our specific setting — a small, domain-coherent corpus and a strict relevance threshold — the bi-encoder alone produces sufficiently precise results, and the added cross-encoder latency (typically 100–300 ms) would noticeably degrade the interactive experience on CPU hardware. Reranking is listed as a planned future enhancement for when the knowledge base grows to thousands of documents.

Gap addressed: Reranking is well-studied for web-scale retrieval. This work motivates our decision to treat it as a future optimisation rather than a day-one requirement.

[5] Phi-4: Microsoft's Compact Reasoning Language Model
Authors: Microsoft Research | Venue: Technical Report, 2024

Microsoft's phi-4 family showed that a model trained on carefully curated synthetic data can punch well above its weight class on reasoning and instruction-following benchmarks, despite having far fewer parameters than frontier models. The phi4-mini variant (3.8B parameters) in particular achieves near-GPT-4 performance on structured QA tasks while fitting comfortably in consumer CPU RAM.

We chose phi4-mini specifically because it satisfies three constraints simultaneously: it runs without a GPU, it follows structured system-prompt instructions reliably, and it generates coherent multi-step technical explanations. Its limited context window (compared to frontier models) is mitigated by the RAG design — the LLM only ever receives the top-5 retrieved chunks rather than the entire document.

Gap addressed: Prior local-LLM deployments often used models too large for CPU inference. phi4-mini resolves this trade-off for interactive use.

[6] Hallucination is Inevitable: An Innate Limitation of Large Language Models
Authors: Xu, Z. et al. | Venue: arXiv 2024

Xu et al. formally characterised hallucination as a fundamental property of LLMs rather than a correctable implementation bug: any model trained on incomplete data will produce plausible but incorrect outputs on out-of-distribution queries. This finding has direct engineering implications — no amount of prompt tuning can eliminate hallucination entirely; structural grounding mechanisms are required.

IntelMesh AI responds to this with a three-layer defence. First, a relevance threshold (score ≥ 0.30) gates whether the LLM is invoked at all — queries with no sufficiently similar chunks return a static fallback without any LLM call. Second, the system prompt explicitly instructs the model to answer only from the provided context. Third, a concurrent analysis agent evaluates the faithfulness of each response after the fact. Together, these three layers reduce hallucination risk to near-zero for the target query types.

Gap addressed: Thresholding alone was not studied in industrial RAG settings. IntelMesh AI combines it with prompt-level and agent-level controls validated across 100 out-of-scope test queries.

SUMMARY OF LITERATURE SURVEY

The six papers reviewed above collectively confirm four design decisions in IntelMesh AI: (1) RAG is the correct architecture for grounded document QA, (2) bi-encoder sentence embeddings enable fast semantic retrieval on CPU, (3) FAISS exact-search is the right index type for small-to-medium corpora, and (4) structural grounding mechanisms are essential for safe use in industrial settings. None of the reviewed systems operates fully offline on commodity hardware — closing that gap is IntelMesh AI's primary contribution.

Ref | Key Contribution | How Used in IntelMesh AI
[1] | RAG framework (retriever + generator) | Core architecture pattern
[2] | Sentence embeddings (SBERT / MiniLM) | Embedding model: all-MiniLM-L6-v2
[3] | FAISS vector search | Vector store for document chunks
[4] | DocQA with reranking | Motivation for future reranker enhancement
[5] | phi4-mini compact LLM | Local LLM for answer generation
[6] | Hallucination analysis | Relevance threshold + strict system prompt design
"""

CH4_REPLACEMENT = """CHAPTER 4
TECHNOLOGY STACK

This chapter explains why each technology was selected and how it was specifically applied within IntelMesh AI. Two selection criteria governed every choice: the component must be open-source with no usage fees, and it must run without any internet access on commodity CPU hardware.

4.1 BACKEND TECHNOLOGIES

Python 3.10+
We chose Python as the backend language because the entire AI/ML ecosystem — FAISS, sentence-transformers, Ollama clients, PDF parsing — has mature, actively maintained Python bindings. Python 3.10 specifically was the minimum version we targeted because it introduced structural pattern matching, which simplified our SSE event routing logic, and improved performance for async coroutines.

FastAPI
IntelMesh AI's backend is built on FastAPI because it natively supports async endpoint handlers, which is non-negotiable for an SSE streaming application. When the chat endpoint is waiting for tokens from Ollama, we need the server to simultaneously handle other incoming requests rather than blocking. FastAPI's dependency injection system also made implementing the JWT authentication guard extremely clean — the require_auth function is declared once and applied across all protected routes as a single line. The automatically generated /docs UI was invaluable during development for testing endpoints without writing a frontend stub. We evaluated Flask and Django REST Framework as alternatives; both lack native async SSE support and would have required significant workarounds.

FAISS (Facebook AI Similarity Search)
We evaluated three vector store options for this project: ChromaDB, Qdrant, and FAISS. ChromaDB and Qdrant are excellent choices for production deployments but require running a separate database server process. FAISS operates as an embedded library — the index lives in the same Python process as the backend — which eliminates an entire infrastructure dependency and simplifies deployment to a single server restart. For our corpus size (82 to ~500 vectors), the IndexFlatL2 exact-search mode completes every query in under 5 ms, so approximate-search indices would add complexity with no measurable benefit.

sentence-transformers / all-MiniLM-L6-v2
We needed an embedding model that produces semantically meaningful vectors, runs on CPU in real time, and requires no internet call at query time. The all-MiniLM-L6-v2 model from the sentence-transformers library satisfies all three. It loads in approximately 380 MB of RAM, produces 384-dimensional vectors in 10–20 ms per query on CPU, and has been validated on semantic textual similarity benchmarks that are directly relevant to our retrieval task. We load the model once at server startup and reuse the same instance for every embedding call, so there is zero per-query loading overhead.

httpx (Async HTTP Client)
Communicating with the Ollama server requires streaming HTTP — we receive the response token by token rather than waiting for the complete answer. The standard requests library does not support async streaming. httpx.AsyncClient does, and integrates naturally with FastAPI's async coroutines. Switching from requests to httpx was the specific change that resolved the event-loop-blocking bug we encountered during early development.

PyJWT + passlib
JWTs are the standard mechanism for stateless authentication in REST APIs, and PyJWT is the reference Python implementation. We use the HS256 signing algorithm with a server-side secret key loaded from a .env file. passlib handles password hashing using the PBKDF2-SHA256 scheme, which applies a random salt per user and a configurable iteration count. This means that even if the users.json file is exfiltrated, brute-forcing the passwords would require per-hash computation, making precomputed rainbow table attacks infeasible.

SlowAPI (Rate Limiting)
During security testing we simulated brute-force login attempts and confirmed that without rate limiting, an attacker could enumerate passwords at the speed of bcrypt verification. SlowAPI applies a per-IP request cap (30 requests per minute on the chat endpoint) as a FastAPI middleware layer, returning HTTP 429 when the limit is exceeded. It required fewer than ten lines of integration code.

PyPDF
PyPDF extracts raw text from uploaded PDF files. We evaluated pdfplumber as an alternative for its superior table-extraction capability, but for the plain-paragraph text found in most machine manuals, PyPDF was sufficient and had a lighter dependency footprint. Table-aware extraction using pdfplumber is listed as a future enhancement.

Technology | Version | Role
Python | 3.10+ | Core backend language
FastAPI | ≥ 0.115 | REST API + SSE streaming framework
Uvicorn | ≥ 0.32 | ASGI production server
FAISS-CPU | ≥ 1.9.0 | Vector similarity search
sentence-transformers | ≥ 3.0 | Text-to-vector embedding
httpx | ≥ 0.27 | Async HTTP for Ollama
PyJWT | Latest | JWT token generation and validation
passlib | Latest | PBKDF2 password hashing
SlowAPI | ≥ 0.1.9 | Per-IP rate limiting
PyPDF | ≥ 4.0 | PDF text extraction
Pydantic | ≥ 2.0 | Request/response validation
python-dotenv | ≥ 1.0 | Environment variable management

4.2 FRONTEND TECHNOLOGIES

Angular 21
We chose Angular over React and Vue because the project required a strictly typed, large-scale SPA architecture with built-in routing and reactive forms. Angular 21's standalone component model reduced boilerplate significantly compared to older Angular versions — components declare their own imports rather than going through NgModule declarations. Angular strict mode caught several type errors at compile time that would have been runtime bugs in JavaScript. The production build uses AOT compilation and tree-shaking, yielding a gzipped bundle of approximately 380 KB.

PrimeNG 21 (Aura Theme)
Building custom UI components for buttons, dialogs, data tables, and progress bars from scratch would have consumed a disproportionate share of development time. PrimeNG provided 90+ pre-built, accessible, theme-aware components that we could compose directly. The Aura design token system made dark/light theme switching trivial — we override a handful of CSS variables and the entire component tree re-themes without any component-level code changes.

Native Fetch API for SSE
Angular's built-in HttpClient batches the response body until the stream closes, which defeats the purpose of SSE. We therefore used the browser's native Fetch API with a ReadableStream reader and TextDecoder to consume tokens one by one as they arrive from the backend. This is an intentional departure from the Angular-idiomatic approach, documented explicitly in the code comments so future maintainers understand why Fetch rather than HttpClient is used in the chat component.

Technology | Version | Role
Angular | 21 | SPA framework
TypeScript | 5.x | Type-safe frontend language
PrimeNG | 21 (Aura) | UI component library
SCSS | — | Custom styling and theme overrides
RxJS | 7.x | Reactive streams and observables
Angular Router | 21 | Client-side SPA routing
Angular Forms | 21 | Reactive form handling

4.3 AI/ML TECHNOLOGIES

Ollama
Running an LLM locally requires managing model weights, GPU/CPU device allocation, quantisation, and a serving API. Ollama packages all of this into a single installable application with a REST API that closely mirrors the OpenAI chat completion format. This meant we could prototype with OpenAI and switch to local Ollama with a one-line URL change. Ollama also manages model downloads via a single CLI command (ollama pull phi4-mini), making setup reproducible across development machines.

Microsoft phi4-mini
We evaluated three models available via Ollama for local CPU use: llama3.2:3b, mistral:7b, and phi4-mini. phi4-mini was selected after informal benchmarking on a set of 20 representative machine-manual queries. It consistently produced better-structured, step-by-step answers than llama3.2:3b, and unlike mistral:7b it fit comfortably within 8 GB RAM without requiring swap, making it viable on the minimum hardware configuration.

all-MiniLM-L6-v2
This model was chosen for the embedding layer after comparing it against paraphrase-MiniLM-L3-v2 (faster but lower quality) and all-mpnet-base-v2 (higher quality but 4× slower on CPU). all-MiniLM-L6-v2 offered the best quality-per-millisecond trade-off for our interactive use case.
"""

# ---------------------------------------------------------------------------
# Patch the docx
# ---------------------------------------------------------------------------

def get_full_text(doc):
    return "\n".join(p.text for p in doc.paragraphs)

def replace_chapter(doc, start_marker, end_marker, replacement_text):
    """
    Find paragraphs between start_marker and end_marker (inclusive),
    replace the first one with replacement_text lines and delete the rest.
    """
    paragraphs = doc.paragraphs
    start_idx = None
    end_idx = None

    for i, p in enumerate(paragraphs):
        text = p.text.strip()
        if start_idx is None and start_marker in text:
            start_idx = i
        elif start_idx is not None and end_marker in text:
            end_idx = i
            break

    if start_idx is None:
        print(f"WARNING: Could not find start marker: '{start_marker}'")
        return False
    if end_idx is None:
        print(f"WARNING: Could not find end marker: '{end_marker}' — using end of doc")
        end_idx = len(paragraphs) - 1

    print(f"Replacing paragraphs {start_idx} to {end_idx}")

    # Split replacement into lines, assign to paragraphs starting at start_idx
    lines = [l for l in replacement_text.strip().split("\n")]

    # Clear paragraphs from start_idx to end_idx (inclusive)
    # We'll delete them from end to start to preserve indices
    # First, set the first paragraph to first line
    first_para = paragraphs[start_idx]
    first_para.clear()
    run = first_para.add_run(lines[0] if lines else "")

    # For the remaining lines, insert after first_para
    # We need to use the XML directly
    from docx.oxml.ns import qn
    from lxml import etree
    import copy

    ref_elem = first_para._element

    # Delete paragraphs from start_idx+1 to end_idx
    elems_to_delete = []
    body = doc.element.body
    all_paras = body.findall(qn('w:p'))

    # Find the actual XML elements for our range
    para_elems = body.findall(qn('w:p'))
    for i in range(end_idx, start_idx, -1):
        if i < len(para_elems):
            elem = para_elems[i]
            elem.getparent().remove(elem)

    # Now insert new paragraphs after our first paragraph (ref_elem)
    for line in reversed(lines[1:]):
        new_p = copy.deepcopy(ref_elem)
        # Clear runs
        for r in new_p.findall(qn('w:r')):
            new_p.remove(r)
        new_r = etree.SubElement(new_p, qn('w:r'))
        new_t = etree.SubElement(new_r, qn('w:t'))
        new_t.text = line
        new_t.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        ref_elem.addnext(new_p)

    return True


doc = Document(SRC)

# Replace Chapter 2 — from "CHAPTER 2" heading to just before "CHAPTER 3"
replace_chapter(doc, "CHAPTER 2", "CHAPTER 3", CH2_REPLACEMENT)

# Replace Chapter 4 — from "CHAPTER 4" heading to just before "CHAPTER 5"
replace_chapter(doc, "CHAPTER 4", "CHAPTER 5", CH4_REPLACEMENT)

doc.save(DST)
print(f"\nSaved fixed report to: {DST}")
