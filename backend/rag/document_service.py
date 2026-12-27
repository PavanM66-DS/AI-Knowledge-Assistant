from backend.rag.document_loader import load_document
from backend.rag.text_splitter import split_text
from backend.rag.vector_store import store_chunks


def process_document(
    file_path: str,
    user_id: int,
    filename: str,
    document_id: str
):

    text = load_document(file_path)

    if not text.strip():
        raise ValueError(
            "The uploaded document contains no extractable text."
        )

    chunks = split_text(text)

    if not chunks:
        raise ValueError(
            "No usable text chunks were generated."
        )

    total_chunks = store_chunks(
        chunks=chunks,
        user_id=user_id,
        document_id=document_id,
        filename=filename
    )

    return {
        "document_id": document_id,
        "filename": filename,
        "total_chunks": total_chunks
    }