import faiss
import numpy as np


def create_faiss_index(embeddings):

    # Convert embeddings to float32
    embeddings = np.asarray(
        embeddings,
        dtype="float32"
    )

    # Get embedding dimensions
    dimension = embeddings.shape[1]

    # Create FAISS index
    index = faiss.IndexFlatIP(dimension)

    # Add embeddings to index
    index.add(embeddings)

    return index


def search_similar_chunks(query, index, chunks, model, top_k=3,threshold=0.3):

    # Generate query embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    # Search for similar vectors
    scores, indices = index.search(
        query_embedding,
        top_k
    )
    

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        if score < threshold:
            continue

        results.append({
            "text": chunks[idx]["text"],
            "metadata": chunks[idx]["metadata"],
            "score": float(score)
        })

    return results