# Replaces pages 10-51 (Chapters 1-8) in the final report with content from
# the plagiarism-fixed document, while preserving the original document's
# page borders and front matter (pages 1-9) and references (pages 52+).
# Output: IntelMeshAI_Final_Fixed.docx

import copy
from docx import Document
from docx.oxml.ns import qn
from lxml import etree

ORIG = r"C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Final53 (3).docx"
FIXED = r"C:\Users\Namrata s\Downloads\plagiarism_report_fixed.docx"
OUT   = r"C:\Users\Namrata s\Downloads\IntelMeshAI_Final_Fixed.docx"


# ---------------------------------------------------------------------------
# Load both documents
# ---------------------------------------------------------------------------
doc_orig  = Document(ORIG)
doc_fixed = Document(FIXED)

orig_body  = doc_orig.element.body
fixed_body = doc_fixed.element.body

# ---------------------------------------------------------------------------
# Find paragraph elements in the original body that correspond to:
#   - The start of Chapter 1 (paragraph index 93 → "CHAPTER 1")
#   - The start of REFERENCES  (paragraph index 439 → "REFERENCES")
# We walk the body children and count only <w:p> elements to match indices.
# ---------------------------------------------------------------------------

def find_body_elem_for_para_index(body, target_para_idx):
    """Return the body child element at which doc.paragraphs[target_para_idx] lives."""
    count = 0
    for child in body:
        tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
        if tag == 'p':
            if count == target_para_idx:
                return child
            count += 1
        elif tag == 'tbl':
            # Count all <w:p> inside the table towards the flat paragraph index
            tbl_paras = child.findall('.//' + qn('w:p'))
            if count + len(tbl_paras) > target_para_idx:
                # The target paragraph is inside this table — return the table
                return child
            count += len(tbl_paras)
    return None

start_elem = find_body_elem_for_para_index(orig_body, 93)   # CHAPTER 1
end_elem   = find_body_elem_for_para_index(orig_body, 439)  # REFERENCES

print(f"Start element tag: {start_elem.tag.split(chr(125))[-1]}")
print(f"Start element text: {start_elem.text or (start_elem.find('.//' + qn('w:t')) is not None and start_elem.find('.//' + qn('w:t')).text) or '(empty)'}")
print(f"End element tag: {end_elem.tag.split(chr(125))[-1]}")
print(f"End element text: {end_elem.text or (end_elem.find('.//' + qn('w:t')) is not None and end_elem.find('.//' + qn('w:t')).text) or '(empty)'}")

# ---------------------------------------------------------------------------
# Collect all body children of the original
# ---------------------------------------------------------------------------
orig_children = list(orig_body)

start_idx_in_body = orig_children.index(start_elem)
end_idx_in_body   = orig_children.index(end_elem)

print(f"\nOriginal body children: {len(orig_children)}")
print(f"Chapters range in body: [{start_idx_in_body} , {end_idx_in_body})")
print(f"  → Keeping [0 : {start_idx_in_body}] (front matter)")
print(f"  → Replacing [{start_idx_in_body} : {end_idx_in_body}] with fixed doc")
print(f"  → Keeping [{end_idx_in_body} :] (references + sectPr)")

# ---------------------------------------------------------------------------
# Collect fixed doc body children (all except the trailing sectPr)
# ---------------------------------------------------------------------------
fixed_children = []
for child in fixed_body:
    tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
    if tag != 'sectPr':
        fixed_children.append(copy.deepcopy(child))

print(f"\nFixed doc body children to insert: {len(fixed_children)}")

# ---------------------------------------------------------------------------
# Copy section properties (borders, margins, page size) from original
# and apply them to paragraphs in the fixed content that have sectPr inside
# pPr. Also, remove any embedded sectPr in the fixed doc paragraphs.
# ---------------------------------------------------------------------------
orig_sectPr = orig_body.find(qn('w:sectPr'))
orig_sectPr_xml = etree.tostring(orig_sectPr)

for elem in fixed_children:
    tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
    if tag == 'p':
        pPr = elem.find(qn('w:pPr'))
        if pPr is not None:
            # Remove any embedded sectPr to avoid section breaks with wrong borders
            embedded_sectPr = pPr.find(qn('w:sectPr'))
            if embedded_sectPr is not None:
                pPr.remove(embedded_sectPr)

# ---------------------------------------------------------------------------
# Rebuild the original document body
# ---------------------------------------------------------------------------
# Remove all children from orig_body except the final sectPr
for child in list(orig_body):
    orig_body.remove(child)

# Re-add: front matter
front_matter = orig_children[:start_idx_in_body]
for elem in front_matter:
    orig_body.append(elem)

# Insert fixed doc content
for elem in fixed_children:
    orig_body.append(elem)

# Re-add: references and everything after
tail_matter = orig_children[end_idx_in_body:]
for elem in tail_matter:
    orig_body.append(elem)

# Ensure the body ends with the original sectPr (it's in tail_matter already,
# but double-check and make sure borders are intact)
final_sectPr = orig_body.find(qn('w:sectPr'))
if final_sectPr is None:
    orig_body.append(copy.deepcopy(orig_sectPr))
else:
    # Replace with original sectPr to guarantee borders
    orig_body.remove(final_sectPr)
    orig_body.append(copy.deepcopy(orig_sectPr))

# ---------------------------------------------------------------------------
# Save
# ---------------------------------------------------------------------------
doc_orig.save(OUT)
print(f"\n✓ Saved: {OUT}")
print(f"  Front matter paragraphs kept : {start_idx_in_body}")
print(f"  Fixed content elements inserted: {len(fixed_children)}")
print(f"  References + tail kept        : {len(orig_children) - end_idx_in_body}")
