"""
Fix: properly insert logo and re-apply all formatting on the final report.
"""
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.parts.image import ImagePart
from docx.image.image import Image as DocxImage
from copy import deepcopy
import os

INPUT  = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Formatted.docx'
OUTPUT = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Formatted.docx'
LOGO   = r'C:\Users\Namrata s\intelMeshAI\screenshots\template_img_0.png'

doc = Document(INPUT)

# ── 1. INSERT LOGO AT TOP OF FRONT PAGE ──────────────────────────────────────
print("Inserting NHCE logo on front page...")

body = doc.element.body
first_para = doc.paragraphs[0]._p   # will insert before this

# Build logo paragraph using python-docx properly
# We need to insert into the document at position 0 of body
# Strategy: add paragraph normally (goes to end), steal its XML + move it

# First, add a proper image paragraph at the end of the document
logo_para = doc.add_paragraph()
logo_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
logo_para.paragraph_format.space_before = Pt(0)
logo_para.paragraph_format.space_after  = Pt(6)
logo_run = logo_para.add_run()
logo_run.add_picture(LOGO, width=Inches(3.8))

# Add a spacing paragraph after it
sp_para = doc.add_paragraph()
sp_para.paragraph_format.space_before = Pt(0)
sp_para.paragraph_format.space_after  = Pt(4)

# Move both paragraphs to the FRONT of the body (before current paragraph[0])
logo_p_el = logo_para._p
sp_p_el   = sp_para._p
body.remove(logo_p_el)
body.remove(sp_p_el)
# Insert at beginning: before the very first element in body
first_child = body[0]
body.insert(0, sp_p_el)
body.insert(0, logo_p_el)

# Verify
has_logo = any(p._p.findall('.//' + qn('a:blip')) for p in doc.paragraphs[:5])
print(f"  Logo in first 5 paragraphs: {has_logo}")

# ── 2. FIX FRONT PAGE TEXT ────────────────────────────────────────────────────
print("Reformatting front page text...")
for p in doc.paragraphs:
    txt = p.text.strip()
    if 'IntelMesh AI' in txt and len(txt) < 20:
        for r in p.runs:
            r.font.size = Pt(22); r.font.bold = True
            r.font.color.rgb = RGBColor(0x94, 0x36, 0x34)
    elif 'RAG Chatbot for Machine Manuals' in txt:
        for r in p.runs:
            r.font.size = Pt(16); r.font.bold = True
            r.font.color.rgb = RGBColor(0x94, 0x36, 0x34)
    elif 'COMPUTER SCIENCE AND ENGINEERING' == txt:
        for r in p.runs:
            r.font.size = Pt(16); r.font.bold = True

print("  Done")

# ── 3. VERIFY TABLE STYLING ────────────────────────────────────────────────────
# Already done in previous run, just verify
t = doc.tables[0] if doc.tables else None
if t:
    shd = t.rows[0].cells[0]._tc.find('.//' + qn('w:shd'))
    fill = shd.get(qn('w:fill')) if shd is not None else 'none'
    print(f"Table[0] header fill: {fill}  (expected: 1F3864)")
    if len(t.rows) > 1:
        shd2 = t.rows[1].cells[0]._tc.find('.//' + qn('w:shd'))
        fill2 = shd2.get(qn('w:fill')) if shd2 is not None else 'none'
        print(f"Table[0] data fill:   {fill2}  (expected: FFFF00)")

# ── 4. VERIFY BORDER + PAGE NUMBER ────────────────────────────────────────────
sec = doc.sections[0]
for hp in sec.header.paragraphs:
    pBdr = hp._p.find('.//' + qn('w:pBdr'))
    if pBdr is not None:
        b = pBdr.find(qn('w:bottom'))
        print(f"Header bottom border: {b.get(qn('w:color')) if b is not None else 'MISSING'}")
for fp in sec.footer.paragraphs:
    fields = [f.text for f in fp._p.findall('.//' + qn('w:instrText'))]
    if fields:
        print(f"Footer page field: {fields}")

# ── 5. SAVE ────────────────────────────────────────────────────────────────────
doc.save(OUTPUT)
sz = os.path.getsize(OUTPUT) // 1024
print(f"\n✅ Saved: {OUTPUT}  ({sz} KB)")
