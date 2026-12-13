from backend.rag.embeddings import model
from backend.rag.vector_store import search_similar_chunks
from backend.rag.generator import generate_answer, rewrite_query


def answer_question(query, index, chunks, top_k=8, chat_history=None):

    # Rewrite the question using conversation history
    search_query = rewrite_query(query, chat_history)

    # Retrieve relevant chunks
    retrieved_chunks = search_similar_chunks(
        query=search_query,
        index=index,
        chunks=chunks,
        model=model,
        top_k=top_k
    )

    # Generate the answer
    answer_stream = generate_answer(
        query=query,
        retrieved_chunks=retrieved_chunks,
        chat_history=chat_history
    )

    return {
        "query": query,
        "answer_stream": answer_stream,
        "sources": retrieved_chunks
    }