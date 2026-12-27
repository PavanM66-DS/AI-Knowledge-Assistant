import os
from dotenv import load_dotenv

from langchain_ollama import OllamaEmbeddings
from backend.config import OLLAMA_HOST


load_dotenv()

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "nomic-embed-text"
)

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_HOST
)


def generate_embedding(text: str) -> list[float]:

    return embeddings.embed_query(text)


def generate_embeddings(texts: list[str]) -> list[list[float]]:

    return embeddings.embed_documents(texts)