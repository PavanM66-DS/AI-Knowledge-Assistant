
from uuid import uuid4

from backend.rag.vector_store import (
    store_chunks,
    search_similar_chunks
)


def test_store_and_search_chunks():

    document_id = str(uuid4())
    user_id = 9999

    chunks = [
        "Python is a programming language.",
        "SQL is used for database management.",
        "Machine learning is a branch of artificial intelligence."
    ]

    total = store_chunks(
        chunks=chunks,
        user_id=user_id,
        document_id=document_id,
        filename="test_document.txt"
    )

    assert total == 3

    results = search_similar_chunks(
        question="What is Python?",
        user_id=user_id,
        top_k=2
    )

    assert len(results) > 0

    print("\nSEARCH RESULTS:")

    for result in results:
        print(result)

    # Verify user-level isolation
    other_user_results = search_similar_chunks(
        question="What is Python?",
        user_id=8888,
        top_k=2
    )

    assert len(other_user_results) == 0
