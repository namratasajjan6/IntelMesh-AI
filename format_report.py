"""
Format IntelMesh AI report:
1. All tables → Table Grid style with bold header row + yellow data rows
2. Page numbers (centred, bottom)
3. Top + bottom border lines on every page (header/footer borders like the image)
4. Fix front page: add NHCE logo + proper formatting
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from copy import deepcopy
import lxml.etree as etree

INPUT  = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Final.docx'
OUTPUT = r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Formatted.docx'
LOGO   = r'C:\Users\Namrata s\intelMeshAI\screenshots\template_img_0.png'

doc = Document(INPUT)

# ═══════════════════════════════════════════════════════════════════
# HELPER: make a border XML element
# ═══════════════════════════════════════════════════════════════════
def make_border_element(tag, color="943634", sz="12", space="1", val="single"):
    el = OxmlElement(tag)
    el.set(qn('w:val'), val)
    el.set(qn('w:color'), color)
    el.set(qn('w:sz'), sz)
    el.set(qn('w:space'), space)
    return el

# ═══════════════════════════════════════════════════════════════════
# 1. FIX FRONT PAGE — Replace first paragraph block with logo + proper header
# ═══════════════════════════════════════════════════════════════════
print("Fixing front page...")

# Find the first paragraph with "A PROJECT REPORT" — rebuild front page before it
body = doc.element.body
all_paras = list(doc.paragraphs)

# Find range of front page (before first page break after title block)
front_page_end = -1
for i, p in enumerate(all_paras):
    txt = p.text.strip()
    if 'CERTIFICATE' in txt and i > 5:
        front_page_end = i
        break

# Build replacement front page content as a new temp doc, then transplant
# We'll insert logo + NHCE header at position 0 of the body

def set_para_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0,
                    space_after=4, line_spacing=1.5):
    fmt = p.paragraph_format
    fmt.alignment = align
    fmt.space_before = Pt(space_before)
    fmt.space_after  = Pt(space_after)
    fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

def add_run(p, text, size=12, bold=False, color=None, italic=False):
    r = p.add_run(text)
    r.font.name  = "Calibri"
    r.font.size  = Pt(size)
    r.font.bold  = bold
    r.font.italic = italic
    if color:
        r.font.color.rgb = RGBColor(*color)
    return r

# Find the first "A PROJECT REPORT" paragraph
proj_report_idx = next((i for i, p in enumerate(all_paras)
                        if 'A PROJECT REPORT' in p.text), -1)

if proj_report_idx >= 0:
    ref_p = all_paras[proj_report_idx]._p

    # --- Insert LOGO paragraph before "A PROJECT REPORT" ---
    logo_p = OxmlElement('w:p')
    logo_pPr = OxmlElement('w:pPr')
    logo_jc = OxmlElement('w:jc'); logo_jc.set(qn('w:val'), 'center')
    logo_spAfter = OxmlElement('w:spacing')
    logo_spAfter.set(qn('w:before'), '0')
    logo_spAfter.set(qn('w:after'), '120')
    logo_pPr.append(logo_jc); logo_pPr.append(logo_spAfter)
    logo_p.append(logo_pPr)
    logo_run = OxmlElement('w:r')
    logo_rdr = OxmlElement('w:drawing')
    # Use python-docx to build the picture run, then steal the XML
    from docx.oxml import OxmlElement as OE
    tmp_doc = Document()
    tmp_p = tmp_doc.add_paragraph()
    tmp_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tmp_r = tmp_p.add_run()
    tmp_r.add_picture(LOGO, width=Inches(3.5))
    pic_xml = tmp_p.runs[0]._r.xml
    # Parse and insert
    pic_el = etree.fromstring(pic_xml)
    # Insert logo para before proj_report para
    ref_p.addprevious(pic_el)
    # Also insert an empty spacing para before logo
    sp_p = OxmlElement('w:p')
    sp_pPr = OxmlElement('w:pPr')
    sp_spacing = OxmlElement('w:spacing')
    sp_spacing.set(qn('w:before'), '0'); sp_spacing.set(qn('w:after'), '60')
    sp_pPr.append(sp_spacing); sp_p.append(sp_pPr)
    pic_el.addprevious(sp_p)
    print("  Logo inserted on front page")

# Fix front page text formatting (reformat runs)
for p in doc.paragraphs:
    if 'A PROJECT REPORT' in p.text:
        for r in p.runs: r.font.size = Pt(16); r.font.bold = True; r.font.name = "Calibri"
    elif 'Mini Project' in p.text and '24CSE48' in p.text:
        for r in p.runs: r.font.size = Pt(16); r.font.bold = True; r.font.name = "Calibri"
    elif 'TITLE OF PROJECT' in p.text or 'IntelMesh A' in p.text or 'RAG Chatbot' in p.text:
        for r in p.runs:
            r.font.size = Pt(20); r.font.bold = True; r.font.name = "Calibri"
            r.font.color.rgb = RGBColor(0x94, 0x36, 0x34)
    elif 'BACHELOR OF ENGINEERING' in p.text:
        for r in p.runs: r.font.size = Pt(14); r.font.bold = True; r.font.name = "Calibri"
    elif 'COMPUTER SCIENCE AND ENGINEERING' in p.text and len(p.text) < 50:
        for r in p.runs: r.font.size = Pt(16); r.font.bold = True; r.font.name = "Calibri"

print("  Front page text reformatted")

# ═══════════════════════════════════════════════════════════════════
# 2. TABLE STYLING — All tables get Table Grid + bold header + yellow data rows
# ═══════════════════════════════════════════════════════════════════
print(f"\nStyling {len(doc.tables)} tables...")

YELLOW = RGBColor(0xFF, 0xFF, 0x00)
HEADER_BG = RGBColor(0x1F, 0x38, 0x64)   # dark navy for header

def set_cell_bg(cell, hex_color):
    """Set cell background shading."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    # Remove existing shd
    for old in tcPr.findall(qn('w:shd')):
        tcPr.remove(old)
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)

def set_cell_border(cell, border_color="943634", sz="8"):
    """Set all borders of a cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for old in tcPr.findall(qn('w:tcBorders')):
        tcPr.remove(old)
    tcBorders = OxmlElement('w:tcBorders')
    for side in ['top', 'left', 'bottom', 'right']:
        b = OxmlElement(f'w:{side}')
        b.set(qn('w:val'), 'single')
        b.set(qn('w:sz'), sz)
        b.set(qn('w:color'), border_color)
        b.set(qn('w:space'), '0')
        tcBorders.append(b)
    tcPr.append(tcBorders)

for tbl_idx, table in enumerate(doc.tables):
    table.style = doc.styles['Table Grid']
    for row_idx, row in enumerate(table.rows):
        for cell in row.cells:
            # Set cell borders
            set_cell_border(cell, border_color="1F3864", sz="8")
            for para in cell.paragraphs:
                para.paragraph_format.space_before = Pt(3)
                para.paragraph_format.space_after  = Pt(3)
                para.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
                for run in para.runs:
                    run.font.name = "Calibri"
                    run.font.size = Pt(11)
                    if row_idx == 0:
                        # Header row: white bold text, navy background
                        run.font.bold  = True
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    else:
                        # Data rows: yellow background
                        run.font.bold  = False
                        run.font.color.rgb = RGBColor(0x00, 0x00, 0x00)
                        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if row_idx == 0:
                set_cell_bg(cell, "1F3864")   # navy header
            else:
                set_cell_bg(cell, "FFFF00")   # yellow data rows

print("  All tables styled")

# ═══════════════════════════════════════════════════════════════════
# 3. HEADER/FOOTER — top border line + bottom border line + page number
# ═══════════════════════════════════════════════════════════════════
print("\nAdding header/footer borders and page numbers...")

# The border color from the image is a dark rose/mauve: ~943634
BORDER_COLOR = "943634"

def add_para_border(para, sides=('bottom',), color="943634", sz="12", space="1"):
    """Add border lines to a paragraph (used in header/footer)."""
    pPr = para._p.get_or_add_pPr()
    pBdr = pPr.find(qn('w:pBdr'))
    if pBdr is None:
        pBdr = OxmlElement('w:pBdr')
        pPr.append(pBdr)
    for side in sides:
        # remove old
        for old in pBdr.findall(qn(f'w:{side}')):
            pBdr.remove(old)
        el = OxmlElement(f'w:{side}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:color'), color)
        el.set(qn('w:sz'), sz)
        el.set(qn('w:space'), space)
        pBdr.append(el)

def make_page_number_para(doc):
    """Create a centred paragraph with auto page number field."""
    p = OxmlElement('w:p')
    pPr = OxmlElement('w:pPr')
    jc = OxmlElement('w:jc'); jc.set(qn('w:val'), 'center')
    spac = OxmlElement('w:spacing')
    spac.set(qn('w:before'), '0'); spac.set(qn('w:after'), '0')
    pPr.append(jc); pPr.append(spac)
    p.append(pPr)
    # Run with page number field
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    sz = OxmlElement('w:sz'); sz.set(qn('w:val'), '20')   # 10pt
    szCs = OxmlElement('w:szCs'); szCs.set(qn('w:val'), '20')
    rPr.append(sz); rPr.append(szCs)
    r.append(rPr)
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    r.append(fldChar1)
    p.append(r)
    r2 = OxmlElement('w:r')
    r2.append(deepcopy(rPr))
    instr = OxmlElement('w:instrText'); instr.text = ' PAGE '; instr.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    r2.append(instr)
    p.append(r2)
    r3 = OxmlElement('w:r')
    r3.append(deepcopy(rPr))
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    r3.append(fldChar2)
    p.append(r3)
    return p

for sec_idx, section in enumerate(doc.sections):
    # ── HEADER: one paragraph with bottom border ──
    header = section.header
    section.header.is_linked_to_previous = False

    # Clear existing header paragraphs
    for p in header.paragraphs:
        for r in p.runs:
            r.text = ''
        # Remove extra paragraphs but keep at least one
    # Keep only the first header paragraph
    hdr_body = header._element
    existing = hdr_body.findall(qn('w:p'))
    # Remove all but first
    for ep in existing[1:]:
        hdr_body.remove(ep)
    hdr_para = header.paragraphs[0]
    hdr_para.clear()
    hdr_para.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hdr_para.paragraph_format.space_before = Pt(0)
    hdr_para.paragraph_format.space_after  = Pt(4)
    # Add bottom border to header paragraph (appears as line below header)
    add_para_border(hdr_para, sides=('bottom',), color=BORDER_COLOR, sz="14", space="1")

    # ── FOOTER: page number centred with top border ──
    footer = section.footer
    section.footer.is_linked_to_previous = False
    ftr_body = footer._element
    existing_f = ftr_body.findall(qn('w:p'))
    for ep in existing_f[1:]:
        ftr_body.remove(ep)
    ftr_para = footer.paragraphs[0]
    ftr_para.clear()
    ftr_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ftr_para.paragraph_format.space_before = Pt(4)
    ftr_para.paragraph_format.space_after  = Pt(0)
    # Add top border to footer paragraph (appears as line above footer)
    add_para_border(ftr_para, sides=('top',), color=BORDER_COLOR, sz="14", space="1")
    # Add page number field to footer
    pg_p = make_page_number_para(doc)
    # Insert page number into footer paragraph as runs
    ftr_para._p.append(pg_p)
    # Actually simpler: append the field runs directly to ftr_para
    # Clear what we added above and redo
    ftr_para._p.remove(pg_p)
    # Add page field directly
    r = OxmlElement('w:r')
    rPr = OxmlElement('w:rPr')
    rFont = OxmlElement('w:rFonts'); rFont.set(qn('w:ascii'), 'Calibri')
    sz_el = OxmlElement('w:sz'); sz_el.set(qn('w:val'), '22')
    rPr.append(rFont); rPr.append(sz_el)
    r.append(rPr)
    fc1 = OxmlElement('w:fldChar'); fc1.set(qn('w:fldCharType'), 'begin')
    r.append(fc1)
    ftr_para._p.append(r)

    r2 = OxmlElement('w:r')
    r2.append(deepcopy(rPr))
    instr = OxmlElement('w:instrText')
    instr.text = ' PAGE '; instr.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    r2.append(instr)
    ftr_para._p.append(r2)

    r3 = OxmlElement('w:r')
    r3.append(deepcopy(rPr))
    fc2 = OxmlElement('w:fldChar'); fc2.set(qn('w:fldCharType'), 'end')
    r3.append(fc2)
    ftr_para._p.append(r3)

    print(f"  Section {sec_idx}: header bottom-border + footer top-border + page number added")

# ═══════════════════════════════════════════════════════════════════
# 4. SET PAGE MARGINS (per instructions)
# ═══════════════════════════════════════════════════════════════════
for section in doc.sections:
    section.left_margin   = Inches(1.25)
    section.right_margin  = Inches(1.0)
    section.top_margin    = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.header_distance = Inches(0.3)
    section.footer_distance = Inches(0.3)

# ═══════════════════════════════════════════════════════════════════
# 5. SAVE
# ═══════════════════════════════════════════════════════════════════
doc.save(OUTPUT)
print(f"\n✅ Formatted report saved to:\n{OUTPUT}")
import os
print(f"   Size: {os.path.getsize(OUTPUT)//1024} KB")
