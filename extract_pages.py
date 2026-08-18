"""
Extracts pages 10 to 51 from the source Word document and saves as a new file.
Does NOT modify the original document.
"""

import os
import win32com.client as win32

SOURCE = r"C:\Users\Namrata s\Downloads\IntelMeshAI_Mini_Project_Report_Final53 (3).docx"
OUTPUT = r"C:\Users\Namrata s\Downloads\plagiarism_report.docx"

START_PAGE = 10
END_PAGE = 51


def extract_pages():
    word = win32.Dispatch("Word.Application")
    word.Visible = False

    try:
        # Open source document (read-only)
        src_doc = word.Documents.Open(SOURCE, ReadOnly=True)

        # Create a new blank document
        new_doc = word.Documents.Add()

        # Get the range covering pages 10 to 51 in the source document
        # GoTo wdGoToPage = 1
        start_range = src_doc.GoTo(1, 1, START_PAGE)  # start of page 10
        end_range   = src_doc.GoTo(1, 1, END_PAGE)    # start of page 51

        # Extend end_range to include all content on page END_PAGE
        end_range.MoveEnd(1, 1)  # move forward one character to capture the page start
        # Collapse to end of that page by moving to end of doc section
        # Better: move to the start of the NEXT page, then step back one char
        if END_PAGE < src_doc.ComputeStatistics(2):  # wdStatisticPages = 2
            next_page_range = src_doc.GoTo(1, 1, END_PAGE + 1)
            end_char = next_page_range.Start - 1
        else:
            end_char = src_doc.Content.End - 1

        # Build the final source range
        src_range = src_doc.Range(start_range.Start, end_char)

        # Copy the range
        src_range.Copy()

        # Paste into new document
        new_doc.Content.Paste()

        # Remove the trailing blank paragraph that Word adds after paste (optional)
        try:
            last_para = new_doc.Paragraphs(new_doc.Paragraphs.Count)
            if last_para.Range.Text.strip() == "":
                last_para.Range.Delete()
        except Exception:
            pass

        # Save new document
        new_doc.SaveAs2(OUTPUT, FileFormat=16)  # 16 = wdFormatXMLDocument (.docx)
        new_doc.Close(False)
        src_doc.Close(False)

        print(f"Done! Saved to:\n  {OUTPUT}")

    except Exception as e:
        print(f"Error: {e}")
        raise
    finally:
        word.Quit()


if __name__ == "__main__":
    if not os.path.exists(SOURCE):
        print(f"Source file not found:\n  {SOURCE}")
    else:
        extract_pages()
