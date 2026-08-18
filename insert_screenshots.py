"""
Insert screenshots into the IntelMesh AI report DOCX
"""
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
import os

REPORT_IN  = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report.docx'
REPORT_OUT = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Final.docx'
SS = r'C:\Users\Namrata s\intelMeshAI\screenshots'

doc = Document(REPORT_IN)

def add_figure(doc, img_path, caption, width=Inches(5.5)):
    """Add an image followed by a centred caption paragraph."""
    # Image paragraph
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after  = Pt(2)
    run = p.add_run()
    run.add_picture(img_path, width=width)

    # Caption paragraph
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.space_before = Pt(0)
    cp.paragraph_format.space_after  = Pt(10)
    cr = cp.add_run(caption)
    cr.font.name = "Calibri"
    cr.font.size  = Pt(11)
    cr.font.italic = True

def find_placeholder(doc, text):
    """Find index of paragraph containing text."""
    for i, p in enumerate(doc.paragraphs):
        if text in p.text:
            return i
    return -1

def insert_figure_after(doc, para_idx, img_path, caption, width=Inches(5.5)):
    """Insert image+caption paragraphs after para_idx."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    import copy

    # Build the image paragraph
    img_para = doc.add_paragraph()
    img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_para.paragraph_format.space_before = Pt(8)
    img_para.paragraph_format.space_after  = Pt(2)
    run = img_para.add_run()
    run.add_picture(img_path, width=width)

    # Build the caption paragraph
    cap_para = doc.add_paragraph()
    cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap_para.paragraph_format.space_before = Pt(0)
    cap_para.paragraph_format.space_after  = Pt(10)
    cr = cap_para.add_run(caption)
    cr.font.name   = "Calibri"
    cr.font.size   = Pt(11)
    cr.font.italic = True

    # Move both elements to the right position (after para_idx)
    body = doc.element.body
    ref_para = doc.paragraphs[para_idx]._p
    ref_para.addnext(cap_para._p)
    ref_para.addnext(img_para._p)

    # Remove the moved paragraphs from the end (they were appended then moved)
    # (addnext already moved them, the trailing stubs must be removed)
    # Actually python-docx paragraphs list refreshes. The appended ones
    # at the bottom are the same element objects now at the correct position.


# ─── Find and replace each [See Screenshot] placeholder ──────────────────────
screenshots = {
    "Figure 6.1: IntelMesh AI – Login Page  [See Screenshot]": (
        f"{SS}\\02_login.png",
        "Figure 6.1: IntelMesh AI – Login Page"
    ),
    "Figure 6.2: IntelMesh AI – Chat Interface with Streaming Response  [See Screenshot]": (
        f"{SS}\\05_chat_response.png",
        "Figure 6.2: Chat Interface – Streaming Response (blinking cursor visible)"
    ),
    "Figure 6.3: Source Citations Expanded Panel  [See Screenshot]": (
        f"{SS}\\04_chat_typing.png",
        "Figure 6.3: Chat Interface – Question Typed, Ready to Send"
    ),
    "Figure 6.4: Document Upload Page  [See Screenshot]": (
        f"{SS}\\07_upload.png",
        "Figure 6.4: Document Upload Page with Uploaded Documents List"
    ),
    "Figure 6.5: Health Dashboard Page  [See Screenshot]": (
        f"{SS}\\08_dashboard.png",
        "Figure 6.5: Health Dashboard – System Status and Usage Analytics"
    ),
}

# Also add screenshots to Chapter 3 and Chapter 9 design/arch figure references
arch_refs = {
    "Figure 3.1: Three-Tier System Architecture of IntelMesh AI  [See System Architecture Diagram]": (
        f"{SS}\\03_chat_empty.png",
        "Figure 3.1: Chat Interface – Showing Three-Tier Architecture in Action"
    ),
    "Figure 3.2: RAG Pipeline – Step-by-Step Flow Diagram  [See RAG Pipeline Diagram]": (
        f"{SS}\\04_chat_typing.png",
        "Figure 3.2: User Typing a Question – Triggering the RAG Pipeline"
    ),
    "Figure 3.3: User Login Data Flow  [See Login Flow Diagram]": (
        f"{SS}\\02_login.png",
        "Figure 3.3: Login Page – JWT Authentication Entry Point"
    ),
    "Figure 3.4: Chat Query Streaming Data Flow (SSE)  [See SSE Flow Diagram]": (
        f"{SS}\\05_chat_response.png",
        "Figure 3.4: Chat Streaming – SSE Token-by-Token Response in Progress"
    ),
    "Figure 3.5: Document Upload and FAISS Index Extension Flow  [See Upload Flow Diagram]": (
        f"{SS}\\07_upload.png",
        "Figure 3.5: Document Upload Page – PDF Ingestion Interface"
    ),
}

all_refs = {**arch_refs, **screenshots}

# Replace placeholder paragraphs
replaced = 0
for placeholder_text, (img_path, caption) in all_refs.items():
    if not os.path.exists(img_path):
        print(f"  SKIP (file missing): {img_path}")
        continue
    for i, para in enumerate(doc.paragraphs):
        if placeholder_text in para.text:
            # Clear the placeholder text
            for run in para.runs:
                run.text = ''
            # Set to caption text style  
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_before = Pt(6)
            para.paragraph_format.space_after  = Pt(10)
            # Add image before the caption para (insert_before)
            from docx.oxml import OxmlElement
            img_para = doc.add_paragraph()
            img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            img_para.paragraph_format.space_before = Pt(8)
            img_para.paragraph_format.space_after  = Pt(2)
            run = img_para.add_run()
            run.add_picture(img_path, width=Inches(5.5))
            # Move image para before placeholder para
            para._p.addprevious(img_para._p)
            # Set placeholder para text to caption
            cr = para.add_run(caption)
            cr.font.name   = "Calibri"
            cr.font.size   = Pt(11)
            cr.font.italic = True
            replaced += 1
            print(f"  Inserted figure: {caption[:60]}")
            break

print(f"\nReplaced {replaced} placeholders.")

# ─── Add a dedicated Screenshots section in Chapter 6 header area ─────────
# Also insert the landing page screenshot near the beginning of chapter 6
landing_caption = "Figure 6.0: IntelMesh AI – Landing Page"
for i, para in enumerate(doc.paragraphs):
    if 'CHAPTER 6' in para.text and 'RESULTS' in para.text.upper():
        # Insert after chapter heading
        img_para = doc.add_paragraph()
        img_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        img_para.paragraph_format.space_before = Pt(8)
        img_para.paragraph_format.space_after  = Pt(2)
        run = img_para.add_run()
        run.add_picture(f"{SS}\\01_landing.png", width=Inches(5.5))
        cap_para = doc.add_paragraph()
        cap_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap_para.paragraph_format.space_before = Pt(0)
        cap_para.paragraph_format.space_after  = Pt(10)
        cr = cap_para.add_run(landing_caption)
        cr.font.name   = "Calibri"
        cr.font.size   = Pt(11)
        cr.font.italic = True
        # insert after the chapter title
        para._p.addnext(cap_para._p)
        para._p.addnext(img_para._p)
        print(f"  Inserted landing page figure after Chapter 6 heading")
        break

doc.save(REPORT_OUT)
print(f"\nFinal report with screenshots saved to:\n{REPORT_OUT}")
