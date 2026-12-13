from backend.services.pdf_processor import extract_text_from_pdf


file_path = "data/uploads/syllabus.pdf"

pages = extract_text_from_pdf(file_path)

for page in pages:

    print(f"\n--- Page {page['page']} ---")

    print(page["text"])