from backend.services.pdf_processor import extract_text_from_pdf

pages = extract_text_from_pdf("data/uploads/syllabus.pdf")

for page in pages[350:353]:
    print(f"\n{'=' * 30}")
    print(f"PAGE {page['page']}")
    print('=' * 30)
    print(page["text"])