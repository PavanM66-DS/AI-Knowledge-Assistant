
import os
import chromadb

from langchain_chroma import Chroma

from backend.rag.embedding_service import embeddings


# ChromaDB persistent storage
CHROMA_DB_PATH = os.getenv(
    "CHROMA_DB_PATH",
    "./chroma_db"
)

chroma_client = chromadb.PersistentClient(
    path=CHROMA_DB_PATH
)


# LangChain Chroma vector store
vector_store = Chroma(
    client=chroma_client,
    collection_name="knowledge_documents",
    embedding_function=embeddings,
    collection_metadata={"hnsw:space": "cosine"}
)


# Store document chunks
def store_chunks(
    chunks: list[str],
    user_id: int,
    document_id: str,
    filename: str
):

    if not chunks:
        raise ValueError("No text chunks to store.")

    ids = [
        f"{document_id}_{i}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "user_id": str(user_id),
            "document_id": document_id,
            "filename": filename,
            "chunk_index": i
        }
        for i in range(len(chunks))
    ]

    vector_store.add_texts(
        texts=chunks,
        metadatas=metadatas,
        ids=ids
    )

    return len(chunks)


# Search similar document chunks
def search_similar_chunks(
    question: str,
    user_id: int,
    top_k: int = 4
):

    results = vector_store.similarity_search(
        query=question,
        k=top_k,
        filter={"user_id": str(user_id)}
    )

    return [
        document.page_content
        for document in results
    ]


# Delete a document and its chunks
def delete_document(
    document_id: str,
    user_id: int
):

    results = vector_store.get(
        where={
            "$and": [
                {"document_id": document_id},
                {"user_id": str(user_id)}
            ]
        },
        include=[]
    )

    ids = results["ids"]

    if not ids:
        return False

    vector_store.delete(ids=ids)

    return True
