
from uuid import uuid4

import pytest

from backend.rag.rag_service import answer_question
from backend.rag.vector_store import (
    store_chunks,
    search_similar_chunks
)


@pytest.mark.asyncio
async def test_langchain_rag():

    user_id = 7777
    document_id = str(uuid4())

    chunks = [
        "Python is a high-level programming language.",
        "Python is widely used in artificial intelligence.",
        "SQL is used to manage relational databases."
    ]

    # Store document chunks
    store_chunks(
        chunks=chunks,
        user_id=user_id,
        document_id=document_id,
        filename="rag_test.txt"
    )

    # Step 1: Test retrieval independently
    retrieved_chunks = search_similar_chunks(
        question="What is Python?",
        user_id=user_id,
        top_k=4
    )

    print("\nRETRIEVED CONTEXT:")

    for chunk in retrieved_chunks:
        print(chunk)

    assert len(retrieved_chunks) > 0

    assert any(
        "programming language" in chunk.lower()
        for chunk in retrieved_chunks
    ), "Relevant Python information was not retrieved."

    # Step 2: Test answer generation
    result = await answer_question(
        question="What is Python?",
        user_id=user_id
    )

    print("\nLANGCHAIN RAG ANSWER:")
    print(result["answer"])

    print("\nSOURCES:")
    print(result["sources"])

    # Step 3: Validate answer
    assert isinstance(result, dict)
    assert isinstance(result["answer"], str)
    assert result["answer"].strip()

    # Step 4: Validate sources
    assert isinstance(result["sources"], list)
    assert result["sources"]

    assert any(
        source["filename"] == "rag_test.txt"
        for source in result["sources"]
    )
