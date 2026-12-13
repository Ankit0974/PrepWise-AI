import json

from backend.services.pdf_processor import extract_text_from_pdf
from backend.services.syllabus_analyzer import analyze_syllabus

from backend.rag.chunker import create_syllabus_chunks
from backend.rag.embeddings import generate_embeddings

from backend.rag.vector_store import create_faiss_index
from backend.rag.pipeline import answer_question


# ==========================================
# 1. PDF TEXT EXTRACTION
# ==========================================

file_path = "data/uploads/syllabus.pdf"

pages = extract_text_from_pdf(file_path)

full_text = "\n".join(
    page["text"] for page in pages
)

print("\n========== PDF EXTRACTION ==========")
print("Total pages extracted:", len(pages))


# ==========================================
# 2. SYLLABUS ANALYSIS
# ==========================================

syllabus = analyze_syllabus(full_text)

print("\n========== SYLLABUS ANALYSIS ==========")
print("Subject:", syllabus.get("subject"))
print("Total units:", len(syllabus.get("units", [])))


# ==========================================
# 3. CHUNKING
# ==========================================

chunks = create_syllabus_chunks(syllabus)

print("\n========== CHUNKING ==========")
print("Total chunks generated:", len(chunks))


# ==========================================
# 4. EMBEDDING GENERATION
# ==========================================

embeddings = generate_embeddings(chunks)

print("\n========== EMBEDDINGS ==========")
print("Embedding shape:", embeddings.shape)


# ==========================================
# 5. FAISS INDEX CREATION
# ==========================================

index = create_faiss_index(embeddings)

print("\n========== FAISS INDEX ==========")
print("Total vectors stored:", index.ntotal)


# ==========================================
# 6. ASK PREPWISE AI
# ==========================================

query = "Which JDBC statements are included in Unit 1?"

result = answer_question(
    query=query,
    index=index,
    chunks=chunks,
    top_k=3
)


# ==========================================
# 7. DISPLAY GENERATED ANSWER
# ==========================================

print("\n========== PREPWISE AI ==========")

print("Question:", result["query"])

print("\nAnswer:")
print(result["answer"])


# ==========================================
# 8. DISPLAY RETRIEVED SOURCES
# ==========================================

print("\n========== RETRIEVED SOURCES ==========")

for i, source in enumerate(result["sources"], start=1):

    print(f"\nSource {i}")

    print("Similarity:", round(source["score"], 3))

    print("Metadata:", source["metadata"])