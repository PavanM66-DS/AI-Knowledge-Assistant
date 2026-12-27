
from uuid import uuid4

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.config import APP_NAME
from backend.database.connection import engine, SessionLocal
from backend.database.models import Base, ChatMessage, User
from backend.services.ollama_service import generate_response
from backend.auth.routes import router as auth_router
from backend.auth.dependencies import get_current_user
from backend.rag.routes import router as document_router

# Create database tables
Base.metadata.create_all(bind=engine)


# Initialize FastAPI
app = FastAPI(title=APP_NAME)

app.include_router(auth_router)
app.include_router(document_router)


# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# Database dependency
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Request model
class ChatRequest(BaseModel):
    message: str
    conversation_id: str | None = None


# Home route
@app.get("/")
def home():
    return {"message": "AI Knowledge Assistant API is running"}


# Protected chat API
@app.post("/api/chat")
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation_id = request.conversation_id or str(uuid4())

    try:
        previous_messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.conversation_id == conversation_id,
                ChatMessage.user_id == current_user.id
            )
            .order_by(ChatMessage.id.asc())
            .all()
        )

        messages = [
            {
                "role": message.role,
                "content": message.content
            }
            for message in previous_messages
        ]

        messages.append({
            "role": "user",
            "content": request.message
        })

        ai_response = await generate_response(messages)

        db.add_all([
            ChatMessage(
                user_id=current_user.id,
                conversation_id=conversation_id,
                role="user",
                content=request.message
            ),
            ChatMessage(
                user_id=current_user.id,
                conversation_id=conversation_id,
                role="assistant",
                content=ai_response
            )
        ])

        db.commit()

        return {
            "conversation_id": conversation_id,
            "user_message": request.message,
            "ai_response": ai_response
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


# Get user's conversations
@app.get("/api/conversations")
def list_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.id.asc())
        .all()
    )

    conversations = {}

    for message in messages:
        conversation_id = message.conversation_id

        if conversation_id not in conversations:
            conversations[conversation_id] = {
                "conversation_id": conversation_id,
                "title": message.content[:40],
                "last_message_id": message.id
            }
        else:
            conversations[conversation_id]["last_message_id"] = message.id

    return sorted(
        conversations.values(),
        key=lambda item: item["last_message_id"],
        reverse=True
    )


# Get one user's conversation
@app.get("/api/conversations/{conversation_id}")
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    messages = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.conversation_id == conversation_id,
            ChatMessage.user_id == current_user.id
        )
        .order_by(ChatMessage.id.asc())
        .all()
    )

    if not messages:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return [
        {
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at
        }
        for message in messages
    ]
