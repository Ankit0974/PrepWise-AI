
import os
import sys
import tempfile

import streamlit as st

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from backend.services.pdf_processor import extract_text_from_pdf

from backend.rag.chunker import create_document_chunks
from backend.rag.embeddings import generate_embeddings
from backend.rag.vector_store import create_faiss_index
from backend.rag.pipeline import answer_question


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PrepWise AI",
    page_icon="📚",
    layout="wide"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

defaults = {
    "index": None,
    "chunks": None,
    "subject": None,
    "chat_history": [],
    "processed_file": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.main-title {
    font-size: 42px;
    font-weight: 700;
    margin-bottom: 0px;
}

.subtitle {
    color: #9CA3AF;
    font-size: 17px;
    margin-bottom: 25px;
}

.stChatMessage {
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.title("📚 PrepWise AI")

    st.caption("Your personal AI study assistant")

    st.divider()

    st.subheader("Upload Educational PDF")

    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button("🚀 Process Document", use_container_width=True):

            temp_path = None

            try:

                with st.spinner("Processing your document..."):

                    # Save uploaded PDF temporarily
                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=".pdf"
                    ) as temp_file:

                        temp_file.write(uploaded_file.getbuffer())
                        temp_path = temp_file.name

                    # Extract PDF text page by page
                    pages = extract_text_from_pdf(temp_path)

                    full_text = "\n".join(
                        page["text"] for page in pages
                    )

                    if not full_text.strip():
                        st.error("Could not extract text from PDF.")
                        st.stop()

                    # Create generic document chunks
                    chunks = create_document_chunks(
                        pages,
                        source=uploaded_file.name
                    )

                    if not chunks:
                        st.error("No educational content found in the PDF.")
                        st.stop()

                    # Generate embeddings
                    embeddings = generate_embeddings(chunks)

                    # Create FAISS index
                    index = create_faiss_index(embeddings)

                    # Save processed document in session state
                    st.session_state.index = index
                    st.session_state.chunks = chunks
                    st.session_state.subject = uploaded_file.name
                    st.session_state.processed_file = uploaded_file.name

                    # Clear previous conversation
                    st.session_state.chat_history = []

                st.success("Document processed successfully!")

            except Exception as e:

                st.error(f"Processing failed: {e}")

            finally:

                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)

    st.divider()

    # Document status
    if st.session_state.index is not None:

        st.success("Document Ready")

        st.write("**Document:**", st.session_state.subject)

        st.write("**Total Chunks:**", len(st.session_state.chunks))

        if st.session_state.processed_file:
            st.caption(f"File: {st.session_state.processed_file}")

    else:

        st.info("Upload and process an educational PDF to begin.")

    st.divider()

    # Clear conversation
    if st.button("🗑️ Clear Chat", use_container_width=True):

        st.session_state.chat_history = []
        st.rerun()


# --------------------------------------------------
# MAIN DASHBOARD
# --------------------------------------------------

st.markdown(
    '<div class="main-title">PrepWise AI 📚</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Upload educational documents. Ask questions. Learn smarter.</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# EMPTY STATE
# --------------------------------------------------

if st.session_state.index is None:

    st.info("👈 Upload an educational PDF from the sidebar to get started.")

    st.markdown("### What can PrepWise AI do?")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📄")
        st.write("**PDF Processing**")
        st.caption("Extract information from educational PDFs.")

    with col2:
        st.markdown("### 🔍")
        st.write("**Smart Retrieval**")
        st.caption("Find relevant information using RAG.")

    with col3:
        st.markdown("### 🤖")
        st.write("**AI Answers**")
        st.caption("Understand concepts with AI-powered explanations.")


# --------------------------------------------------
# CHAT INTERFACE
# --------------------------------------------------

else:

    st.success(
        f"Currently studying: {st.session_state.subject}"
    )

    st.divider()

    st.subheader("💬 Ask your document")

    # Display previous conversation
    for chat in st.session_state.chat_history:

        with st.chat_message("user"):
            st.write(chat["question"])

        with st.chat_message("assistant"):

            st.markdown(chat["answer"])

            with st.expander("📖 Retrieved Sources"):

                for i, source in enumerate(chat["sources"], start=1):

                    st.markdown(f"**Source {i}**")

                    st.write(
                        "Similarity:",
                        round(source["score"], 3)
                    )

                    st.write(
                        "**Document:**",
                        source["metadata"].get("source", "Unknown")
                    )

                    st.write(
                        "**Page:**",
                        source["metadata"].get("page", "Unknown")
                    )

                    st.write(source["text"])

                    st.divider()

    # Chat input
    question = st.chat_input(
        "Ask something about your document..."
    )

    if question:

        # Display user question
        with st.chat_message("user"):
            st.write(question)

        # Generate answer
        with st.chat_message("assistant"):

            try:

                # Retrieve relevant chunks
                with st.spinner("Searching your document..."):

                    result = answer_question(
                        query=question,
                        index=st.session_state.index,
                        chunks=st.session_state.chunks,
                        top_k=8,
                        chat_history=st.session_state.chat_history
                    )

                # Stream the generated answer
                answer = st.write_stream(
                    result["answer_stream"]
                )

                # Display retrieved sources
                with st.expander("📖 Retrieved Sources"):

                    for i, source in enumerate(
                        result["sources"], start=1
                    ):

                        st.markdown(f"**Source {i}**")

                        st.write(
                            "Similarity:",
                            round(source["score"], 3)
                        )

                        st.write(
                            "**Document:**",
                            source["metadata"].get("source", "Unknown")
                        )

                        st.write(
                            "**Page:**",
                            source["metadata"].get("page", "Unknown")
                        )

                        st.write(source["text"])

                        st.divider()

                # Save complete answer in conversation history
                st.session_state.chat_history.append({
                    "question": question,
                    "answer": answer,
                    "sources": result["sources"]
                })

            except Exception as e:

                st.error(f"Something went wrong: {e}")
