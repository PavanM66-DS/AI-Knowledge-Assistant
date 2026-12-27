
from backend.rag.embedding_service import (
    generate_embedding,
    generate_embeddings
)


def test_single_embedding():

    text = "Python is used in artificial intelligence."

    embedding = generate_embedding(text)

    print("\nSingle embedding dimension:", len(embedding))

    assert len(embedding) == 768


def test_multiple_embeddings():

    texts = [
        "Python is a programming language.",
        "SQL is used for database management."
    ]

    embeddings = generate_embeddings(texts)

    print("\nTotal embeddings:", len(embeddings))
    print("Embedding dimension:", len(embeddings[0]))

    assert len(embeddings) == 2
    assert all(len(embedding) == 768 for embedding in embeddings)
