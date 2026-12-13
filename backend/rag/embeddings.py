from sentence_transformers import SentenceTransformer


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load the model
model = SentenceTransformer(MODEL_NAME, device="cpu")


def generate_embeddings(chunks):

    # Extract text from chunks
    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # Convert text into numerical vectors
    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    return embeddings