# AI Knowledge Assistant

A full-stack AI-powered knowledge assistant that allows users to upload documents and ask questions using a locally running Large Language Model (LLM). It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate context-aware answers.

## Features

- **AI Chat:** Chat with a locally hosted LLM using Ollama.
- **User Authentication:** Secure registration and login using JWT authentication.
- **Document Upload:** Upload PDF and TXT documents.
- **RAG Pipeline:** Ask questions based on uploaded document content.
- **Vector Search:** Store and retrieve document embeddings using ChromaDB.
- **Conversation History:** Access previous chat conversations.
- **Document Management:** View and delete uploaded documents.
- **REST API:** Backend APIs built using FastAPI.
- **Containerization:** Docker and Docker Compose support.

## Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| LLM | Ollama, Llama 3.2 |
| RAG | LangChain |
| Embeddings | Ollama Embeddings, nomic-embed-text |
| Vector Database | ChromaDB |
| Database | MySQL |
| Authentication | JWT |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| API Documentation | Swagger UI |

## Architecture

```text
                  USER
                   |
                   v
          HTML / CSS / JavaScript
                   |
                   v
              FastAPI
                   |
          +--------+--------+
          |        |        |
          v        v        v
       MySQL    Ollama    RAG Pipeline
                  |           |
                  v           v
                LLM        LangChain
                              |
                              v
                         Embeddings
                              |
                              v
                           ChromaDB
                              |
                              v
                       Retrieved Context
                              |
                              v
                         LLM Response
```

## Project Structure

```text
AI_Knowledge_Assistant/
|
|-- backend/
|   |-- auth/
|   |-- database/
|   |-- rag/
|   |-- services/
|   |-- config.py
|   |-- main.py
|
|-- frontend/
|   |-- index.html
|   |-- login.html
|   |-- register.html
|   |-- style.css
|   |-- script.js
|
|-- tests/
|
|-- uploads/
|-- chroma_db/
|
|-- Dockerfile
|-- docker-compose.yml
|-- requirements.txt
|-- .dockerignore
|-- .gitignore
|-- .env.example
```

## Prerequisites

- Python 3.13
- MySQL 8
- Ollama
- Docker Desktop
- Git

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/PavanM66-DS/AI-Knowledge-Assistant.git
cd AI-Knowledge-Assistant
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a template.

Update the database credentials and JWT secret with your own values.

### 5. Configure Ollama

Pull the required models:

```bash
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

Ensure Ollama is running.

### 6. Configure MySQL

Create the database:

```sql
CREATE DATABASE ai_knowledge_assistant;
```

Update your MySQL connection settings in `.env`.

### 7. Start the backend

```bash
uvicorn backend.main:app --reload
```

API documentation:

http://localhost:8000/docs

### 8. Start the frontend

Open the frontend folder using VS Code Live Server. Use port 5500 or 5501 to match the configured backend CORS origins.

## Run Using Docker

Build and start the backend:

```bash
docker compose up --build
```

Stop the application:

```bash
docker compose down
```

Swagger documentation:

http://localhost:8000/docs

**Note:** The current Docker Compose configuration connects to MySQL and Ollama running on the Windows host. These services must be running separately.

## Testing

Run the test suite from the project root:

```bash
python -m pytest -v
```

## Security

- Environment variables and credentials are excluded from Git.
- `.env.example` provides configuration placeholders.
- Passwords are hashed before storage.
- Protected API endpoints use JWT authentication.
- Uploaded document content is treated as untrusted input in the RAG prompt.

## Future Improvements

- Persistent RAG conversation history.
- Support for additional document formats.
- Cloud deployment.
- Improved document processing and retrieval.
- More comprehensive automated testing.

## Author

**Pavan M.**

GitHub: https://github.com/PavanM66-DS

---

*Built as a hands-on project exploring local LLMs, Retrieval-Augmented Generation, backend development, databases and containerization.*