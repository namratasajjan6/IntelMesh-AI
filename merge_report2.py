# Replaces Chapters 1-8 (pages 10-51) in the final report with
# rewritten content from plagiarism_report_fixed.docx.
# Preserves front matter (pages 1-9), References (pages 52+), and page borders.
# Output: IntelMeshAI_Final_Fixed.docx

import copy
from docx import Document
from docx.oxml.ns import qn

ORIG  = "C:\\Users\\Namrata s\\Downloads\\IntelMeshAI_Mini_Project_Report_Final53 (3).docx"
FIXED = "C:\\Users\\Namrata s\\Downloads\\plagiarism_report_fixed.docx"
OUT   = "C:\\Users\\Namrata s\\Downloads\\IntelMeshAI_Final_Fixed.docx"

doc_orig  = Document(ORIG)
doc_fixed = Document(FIXED)

orig_body  = doc_orig.element.body
fixed_body = doc_fixed.element.body

# ── helpers ─────────────────────────────────────────────────────────────────

def para_text(elem):
    return "".join(t.text or "" for t in elem.findall(".//" + qn("w:t"))).strip()

def find_child_by_text(body, text):
    for child in body:
        local = child.tag.split("}")[-1] if "}" in child.tag else child.tag
        if local == "p" and para_text(child) == text:
            return child
    return None

# ── locate boundaries ────────────────────────────────────────────────────────

start_elem = find_child_by_text(orig_body, "CHAPTER 1")
end_elem   = find_child_by_text(orig_body, "REFERENCES")

if start_elem is None:
    raise ValueError("Could not find 'CHAPTER 1' in original document")
if end_elem is None:
    raise ValueError("Could not find 'REFERENCES' in original document")

print("Start:", para_text(start_elem))
print("End  :", para_text(end_elem))

orig_children = list(orig_body)
si = orig_children.index(start_elem)
ei = orig_children.index(end_elem)
print("Body child indices: start=%d  end=%d  total=%d" % (si, ei, len(orig_children)))

# ── collect fixed-doc children (skip trailing sectPr) ────────────────────────

fixed_children = []
for child in fixed_body:
    local = child.tag.split("}")[-1] if "}" in child.tag else child.tag
    if local != "sectPr":
        cloned = copy.deepcopy(child)
        # Strip any embedded sectPr inside paragraph pPr (section breaks)
        if local == "p":
            pPr = cloned.find(qn("w:pPr"))
            if pPr is not None:
                esectPr = pPr.find(qn("w:sectPr"))
                if esectPr is not None:
                    pPr.remove(esectPr)
        fixed_children.append(cloned)

print("Fixed children to insert:", len(fixed_children))

# ── preserve original sectPr (page borders, margins) ─────────────────────────

orig_sectPr = copy.deepcopy(orig_body.find(qn("w:sectPr")))

# ── rebuild body ─────────────────────────────────────────────────────────────

for child in list(orig_body):
    orig_body.remove(child)

for elem in orig_children[:si]:          # front matter (pages 1-9)
    orig_body.append(elem)

for elem in fixed_children:              # rewritten chapters (pages 10-51)
    orig_body.append(elem)

for elem in orig_children[ei:]:          # references + original sectPr
    orig_body.append(elem)

# Guarantee the final sectPr uses original borders
final_sectPr = orig_body.find(qn("w:sectPr"))
if final_sectPr is not None:
    orig_body.remove(final_sectPr)
orig_body.append(orig_sectPr)

# ── save ─────────────────────────────────────────────────────────────────────

doc_orig.save(OUT)
print("Saved:", OUT)
print("  Front matter : %d elements" % si)
print("  Replaced     : %d elements (chapters 1-8)" % (ei - si))
print("  Inserted     : %d elements (fixed content)" % len(fixed_children))
print("  References+  : %d elements" % (len(orig_children) - ei))
