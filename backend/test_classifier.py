from backend.services.pdf_processor import extract_text_from_pdf
from backend.services.document_classifier import classify_document


file_path = "data/uploads/pyq.pdf"

pages = extract_text_from_pdf(file_path)

full_text = "\n".join(
    page["text"] for page in pages
)

result = classify_document(full_text)

print("Document Classification:", result)