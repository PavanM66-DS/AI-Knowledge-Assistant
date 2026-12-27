
import uuid
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)
from pydantic import BaseModel

from backend.auth.dependencies import get_current_user
from backend.database.models import User
from backend.rag.document_service import process_document
from backend.rag.rag_service import answer_question
from backend.rag.vector_store import vector_store, delete_document


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024


class RAGQuestionRequest(BaseModel):
    question: str


# =====================================
# 1. UPLOAD DOCUMENT
# =====================================

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):

    extension = Path(file.filename or "").suffix.lower()

    if extension not in [".pdf", ".txt"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and TXT files are supported."
        )

    document_id = str(uuid.uuid4())

    safe_filename = f"{current_user.id}_{document_id}{extension}"
    file_path = UPLOAD_DIR / safe_filename

    try:

        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size cannot exceed 10 MB."
            )

        if not content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        file_path.write_bytes(content)

        result = process_document(
            file_path=str(file_path),
            user_id=current_user.id,
            filename=file.filename or safe_filename,
            document_id=document_id
        )

        return {
            "message": "Document uploaded and processed successfully",
            **result
        }

    except HTTPException:
        raise

    except Exception as e:

        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        await file.close()


# =====================================
# 2. LIST DOCUMENTS
# =====================================

@router.get("/")
def list_documents(
    current_user: User = Depends(get_current_user)
):

    results = vector_store.get(
        where={"user_id": str(current_user.id)},
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"] or []:

        document_id = metadata["document_id"]

        documents[document_id] = {
            "document_id": document_id,
            "filename": metadata["filename"]
        }

    return list(documents.values())


# =====================================
# 3. DELETE DOCUMENT
# =====================================

@router.delete("/{document_id}")
def remove_document(
    document_id: str,
    current_user: User = Depends(get_current_user)
):

    try:

        deleted = delete_document(
            document_id=document_id,
            user_id=current_user.id
        )

        if not deleted:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        for extension in [".pdf", ".txt"]:

            file_path = UPLOAD_DIR / (
                f"{current_user.id}_{document_id}{extension}"
            )

            file_path.unlink(missing_ok=True)

        return {
            "message": "Document deleted successfully",
            "document_id": document_id
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# =====================================
# 4. ASK QUESTIONS USING RAG
# =====================================

@router.post("/ask")
async def ask_document_question(
    request: RAGQuestionRequest,
    current_user: User = Depends(get_current_user)
):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    try:

        result = await answer_question(
            question=request.question,
            user_id=current_user.id
        )

        return {
            "question": request.question,
            "answer": result["answer"],
            "sources": result["sources"]
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
