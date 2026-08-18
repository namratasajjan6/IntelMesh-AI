from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.shared import Pt


OUTPUT = Path(__file__).resolve().parent / "docs" / "IntelMeshAI_Mini_Project_Writeup.docx"


SECTIONS = [
    (
        "1. Introduction",
        [
            (
                "IntelMesh AI is an AI-powered mini project developed to simplify the use of large machine manuals and technical documents. "
                "The system combines an Angular frontend, a FastAPI backend, a FAISS vector store, and a locally hosted large language model to "
                "create a Retrieval-Augmented Generation (RAG) chatbot. Instead of manually reading through lengthy PDF manuals, users can ask "
                "questions in natural language and receive clear, context-grounded answers."
            ),
            (
                "The project is designed for offline and privacy-sensitive environments where internet access may be limited or where document data "
                "must remain on local infrastructure. It also supports document upload, chat history, source citations, authentication, and a basic "
                "system health dashboard for monitoring the application."
            ),
        ],
        [],
    ),
    (
        "2. Objectives",
        [
            "The main objectives of IntelMesh AI are listed below.",
        ],
        [
            "To provide a conversational interface for querying machine manuals.",
            "To reduce the time required to locate technical information in large PDF documents.",
            "To generate answers grounded in retrieved document content rather than unsupported text.",
            "To allow users to upload additional manuals and extend the knowledge base dynamically.",
            "To maintain secure access, session history, and basic system analytics.",
        ],
    ),
    (
        "3. Problem Statement",
        [
            (
                "Technicians, students, and operators often work with machine manuals that contain hundreds of pages of dense technical content. "
                "Finding a specific troubleshooting step, operating procedure, or error-code explanation using manual search is slow and inefficient. "
                "Traditional keyword search is also limited because it depends on exact terms and often returns too many irrelevant results."
            ),
            (
                "Cloud-based AI assistants are not always suitable in industrial settings because of privacy concerns, unreliable connectivity, and the "
                "need to keep sensitive documents inside the organization. Therefore, there is a need for a local intelligent assistant that can read "
                "machine manuals, retrieve relevant content, and answer user queries accurately and quickly."
            ),
        ],
        [],
    ),
    (
        "4. Requirement Specification",
        [
            "The system requirements are divided into functional requirements and non-functional requirements.",
        ],
        [
            "Functional Requirements:\n1. The system shall allow user registration and login using JWT-based authentication.\n2. The system shall accept natural language questions from authenticated users.\n3. The system shall retrieve relevant text chunks from machine manuals using semantic search.\n4. The system shall generate responses using a local language model based only on retrieved context.\n5. The system shall stream responses to the interface in real time.\n6. The system shall display source references for generated answers.\n7. The system shall allow users to upload PDF documents and add them to the knowledge base.\n8. The system shall allow users to view and delete uploaded documents.\n9. The system shall maintain chat history for each user session.\n10. The system shall provide a health dashboard showing model, uptime, chunk count, and uploaded document count.",
            "Non-Functional Requirements:\n1. The application should run fully on local infrastructure without requiring cloud APIs.\n2. The interface should be responsive on desktop and mobile devices.\n3. Passwords must be stored securely using hashing.\n4. Protected routes and APIs must reject unauthenticated access.\n5. The system should return relevant results with low latency for common queries.\n6. The application should support maintainable modular code across frontend and backend layers.\n7. The system should include rate limiting and input validation for safer usage.",
        ],
    ),
    (
        "5. Design",
        [
            (
                "The project follows a full-stack client-server architecture. The frontend is developed in Angular and provides the user interface for "
                "login, chat, upload, and dashboard features. The backend is developed using FastAPI and exposes REST endpoints for authentication, chat, "
                "history, document upload, and health monitoring."
            ),
            (
                "A FAISS vector index stores document embeddings produced by the all-MiniLM-L6-v2 model. When a user submits a question, the query is "
                "converted into an embedding, compared with stored document vectors, and the top relevant chunks are selected. These chunks are then sent "
                "to the local phi4-mini model through Ollama so that the answer is generated from actual document context."
            ),
            (
                "The design also includes a document updater module that supports adding new PDFs and rebuilding index data when a document is deleted. "
                "JSON files are used for lightweight persistence of users, sessions, metadata, and chunk mappings. This design keeps the solution simple, "
                "cost-effective, and suitable for mini project implementation."
            ),
        ],
        [
            "Major Design Modules: Angular frontend, authentication service, chat and history modules, upload module, dashboard module, FastAPI routes, RAG loader and retriever, FAISS index, Ollama integration, and JSON-based persistence.",
            "System Flowchart:",
            "[User Login / Query] -> [Angular Frontend] -> [FastAPI Backend] -> [Embed User Query] -> [Search FAISS Index] -> [Retrieve Relevant Chunks] -> [Send Context to Ollama] -> [Generate Answer] -> [Stream Response to Frontend] -> [Display Answer with Sources]",
        ],
    ),
    (
        "6. Methodology",
        [
            (
                "The project is implemented using the Retrieval-Augmented Generation methodology. First, machine manuals are processed and split into smaller "
                "text chunks. Each chunk is converted into a vector embedding and stored in a FAISS index. During runtime, a user query is embedded using the "
                "same model and matched against the stored vectors to retrieve the most relevant context."
            ),
            (
                "The retrieved context is then combined with a controlled system prompt and forwarded to the local language model for answer generation. "
                "The response is streamed back to the user interface, while source chunks and analysis metadata are prepared in parallel. Uploaded documents "
                "follow the same pipeline so that the knowledge base can grow without changing the core architecture."
            ),
            (
                "From a development perspective, the methodology also follows modular implementation: frontend and backend were built separately, APIs were "
                "integrated incrementally, and features such as authentication, chat history, uploads, and monitoring were validated as independent modules "
                "before end-to-end usage."
            ),
        ],
        [
            "Workflow Summary: document extraction -> chunking -> embedding -> FAISS indexing -> query embedding -> retrieval -> prompt assembly -> LLM generation -> streaming response -> source and history persistence.",
        ],
    ),
    (
        "7. Expected Outcomes",
        [
            (
                "The expected outcome of this project is a working local AI assistant that helps users interact with technical manuals more efficiently. The "
                "system should reduce search time, improve access to troubleshooting information, and provide a more user-friendly alternative to manually "
                "reading long PDF documents."
            ),
            (
                "The final solution is expected to demonstrate accurate context-based question answering, secure user login, real-time response streaming, "
                "upload-driven knowledge expansion, session history management, and a responsive interface. It should also show that local RAG systems can be "
                "practical for educational and industrial applications without relying on paid cloud services."
            ),
        ],
        [
            "Users can obtain answers faster than manual document search.",
            "Answers remain grounded in actual manual content through source retrieval.",
            "The system can be extended with new PDF manuals over time.",
            "The project demonstrates applied concepts from AI, web development, information retrieval, and software engineering in a single mini project.",
        ],
    ),
]


def style_run(run, size=12, bold=False):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold


def add_paragraph(doc, text, *, size=12, bold=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6):
    paragraph = doc.add_paragraph()
    paragraph.alignment = align
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    paragraph.paragraph_format.space_after = Pt(space_after)
    run = paragraph.add_run(text)
    style_run(run, size=size, bold=bold)
    return paragraph


def add_flowchart(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    paragraph.paragraph_format.space_after = Pt(6)
    run = paragraph.add_run(text)
    run.font.name = "Courier New"
    run.font.size = Pt(11)
    run.font.bold = False
    return paragraph


def build_document():
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Pt(54)
    section.bottom_margin = Pt(54)
    section.left_margin = Pt(90)
    section.right_margin = Pt(72)

    add_paragraph(
        doc,
        "IntelMesh AI Mini Project Write-Up",
        size=18,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=12,
    )
    add_paragraph(
        doc,
        "AI-Powered RAG Chatbot for Machine Manuals",
        size=14,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        space_after=18,
    )

    for heading, paragraphs, bullets in SECTIONS:
        add_paragraph(doc, heading, size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=8)
        for paragraph in paragraphs:
            add_paragraph(doc, paragraph)
        for bullet in bullets:
            if heading == "5. Design" and bullet == "System Flowchart:":
                add_paragraph(doc, bullet, size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
                continue
            if heading == "5. Design" and bullet.startswith("[User Login / Query]"):
                add_flowchart(
                    doc,
                    "[User Login / Query]\n"
                    "          |\n"
                    "          v\n"
                    "[Angular Frontend]\n"
                    "          |\n"
                    "          v\n"
                    "[FastAPI Backend]\n"
                    "          |\n"
                    "          v\n"
                    "[Embed User Query]\n"
                    "          |\n"
                    "          v\n"
                    "[Search FAISS Index]\n"
                    "          |\n"
                    "          v\n"
                    "[Retrieve Relevant Chunks]\n"
                    "          |\n"
                    "          v\n"
                    "[Send Context to Ollama]\n"
                    "          |\n"
                    "          v\n"
                    "[Generate Answer]\n"
                    "          |\n"
                    "          v\n"
                    "[Stream Response to Frontend]\n"
                    "          |\n"
                    "          v\n"
                    "[Display Answer with Sources]"
                )
                continue
            bullet_paragraph = doc.add_paragraph(style="List Bullet")
            bullet_paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
            bullet_paragraph.paragraph_format.space_after = Pt(3)
            run = bullet_paragraph.add_run(bullet)
            style_run(run)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.save(OUTPUT)
        return OUTPUT
    except PermissionError:
        fallback = OUTPUT.with_name(f"{OUTPUT.stem}_updated{OUTPUT.suffix}")
        doc.save(fallback)
        return fallback


if __name__ == "__main__":
    output_path = build_document()
    print(f"Created {output_path}")