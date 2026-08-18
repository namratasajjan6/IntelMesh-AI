from docx import Document
from docx.oxml.ns import qn

doc = Document(r'C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Formatted.docx')

has_logo = any(p._p.findall('.//' + qn('a:blip')) for p in doc.paragraphs[:10])
print(f'Logo on front page: {has_logo}')
print(f'Total tables: {len(doc.tables)}')

if doc.tables:
    t = doc.tables[0]
    fill_key = qn('w:fill')
    shd = t.rows[0].cells[0]._tc.find('.//' + qn('w:shd'))
    print(f'  Header cell fill: {shd.get(fill_key) if shd is not None else "none"}')
    if len(t.rows) > 1:
        shd2 = t.rows[1].cells[0]._tc.find('.//' + qn('w:shd'))
        print(f'  Data row fill:    {shd2.get(fill_key) if shd2 is not None else "none"}')

sec = doc.sections[0]
for hp in sec.header.paragraphs:
    pBdr = hp._p.find('.//' + qn('w:pBdr'))
    if pBdr is not None:
        b = pBdr.find(qn('w:bottom'))
        print(f'  Header bottom border color: {b.get(qn("w:color")) if b is not None else "none"}')

for fp in sec.footer.paragraphs:
    pBdr = fp._p.find('.//' + qn('w:pBdr'))
    if pBdr is not None:
        t2 = pBdr.find(qn('w:top'))
        print(f'  Footer top border color: {t2.get(qn("w:color")) if t2 is not None else "none"}')
    for f in fp._p.findall('.//' + qn('w:instrText')):
        print(f'  Footer field text: {f.text}')
