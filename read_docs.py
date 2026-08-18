from docx import Document
import sys

files = [
    r'C:\Users\Namrata s\Downloads\Instructions for Preparing Report (1).docx',
    r'C:\Users\Namrata s\Downloads\1. Front and Certificate- Mini Project Report (1).docx',
    r'C:\Users\Namrata s\Downloads\2. Abstract, Ack, Table of contents- Mini project format (1).docx',
]

for f in files:
    print(f"\n{'='*60}")
    print(f"FILE: {f}")
    print('='*60)
    try:
        doc = Document(f)
        for i, para in enumerate(doc.paragraphs):
            if para.text.strip():
                print(f"[{i}] STYLE={para.style.name!r:30s} | {para.text}")
        # Also check tables
        for ti, table in enumerate(doc.tables):
            print(f"\n[TABLE {ti}]")
            for row in table.rows:
                print(" | ".join(cell.text.strip() for cell in row.cells))
    except Exception as e:
        print(f"ERROR: {e}")
