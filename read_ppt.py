from pptx import Presentation

prs = Presentation(r'C:\Users\Namrata s\Downloads\Mini Project Review 2_Final (2).pptx')

for i, slide in enumerate(prs.slides):
    print(f"\n{'='*40}")
    print(f"SLIDE {i+1}")
    print('='*40)
    for shape in slide.shapes:
        if shape.has_text_frame:
            for para in shape.text_frame.paragraphs:
                text = para.text.strip()
                if text:
                    print(text)
