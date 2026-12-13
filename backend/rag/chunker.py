from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_text(text, chunk_size=1000, overlap=150):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", " ", ""]
    )

    return splitter.split_text(text)


def create_syllabus_chunks(syllabus):

    chunks = []

    subject = syllabus.get("subject")

    # 1. Create overview chunk
    overview = syllabus.get("overview")

    if overview:

        chunks.append({
            "text": f"Subject: {subject}\nOverview: {overview}",
            "metadata": {
                "subject": subject,
                "section": "overview"
            }
        })

    # 2. Create prerequisites chunk
    prerequisites = syllabus.get("prerequisites")

    if prerequisites:

        chunks.append({
            "text": f"Subject: {subject}\nPrerequisites: {prerequisites}",
            "metadata": {
                "subject": subject,
                "section": "prerequisites"
            }
        })

    # 3. Create objectives chunk
    objectives = syllabus.get("course_objectives", [])

    if objectives:

        text = (
            f"Subject: {subject}\n"
            "Course Objectives:\n"
            + "\n".join(objectives)
        )

        chunks.append({
            "text": text,
            "metadata": {
                "subject": subject,
                "section": "objectives"
            }
        })

    # 4. Create unit-wise chunks
    for unit in syllabus.get("units", []):

        unit_text = (
            f"Subject: {subject}\n"
            f"Unit {unit['unit_number']}: {unit['unit_title']}\n"
            "Topics:\n"
            + "\n".join(unit["topics"])
        )

        unit_chunks = split_text(unit_text)

        for chunk in unit_chunks:

            chunks.append({
                "text": chunk,
                "metadata": {
                    "subject": subject,
                    "unit_number": unit["unit_number"],
                    "unit_title": unit["unit_title"],
                    "section": "unit"
                }
            })

    return chunks
def create_document_chunks(
    pages,
    source="uploaded_document",
    chunk_size=1000,
    overlap=150
):
    chunks = []

    for page in pages:

        page_number = page["page"]
        page_text = page["text"]

        if not page_text.strip():
            continue

        page_chunks = split_text(
            page_text,
            chunk_size=chunk_size,
            overlap=overlap
        )

        for chunk in page_chunks:

            chunks.append({
                "text": chunk,
                "metadata": {
                    "source": source,
                    "page": page_number
                }
            })

    return chunks