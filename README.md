# Enterprise AI Knowledge Copilot

A local retrieval-augmented generation (RAG) application
for document-based question answering.

## Features

- PDF ingestion and text extraction
- Overlapping document chunking
- Semantic embeddings and vector retrieval
- Local LLM-based extractive question answering
- Document and page-level source citations
- React conversational interface
- Persistent ChromaDB vector storage

## Technology Stack

- Frontend: React, Vite, CSS, Lucide
- Backend: Python, FastAPI
- Vector database: ChromaDB
- LLM: Ollama, Llama 3.2 1B
- Embeddings: Nomic Embed Text
- PDF processing: PyMuPDF

## Architecture

PDF -> Text Extraction -> Chunking -> Embeddings -> ChromaDB

Question -> Semantic Retrieval -> Local LLM -> Answer + Citations

## Getting Started

Requirements: Python 3.12, Node.js and Ollama.

Download the models:

    ollama pull llama3.2:1b
    ollama pull nomic-embed-text

Install backend dependencies:

    python3.12 -m venv .venv
    source .venv/bin/activate
    pip install -r backend/requirements.txt

Start the backend:

    cd backend
    python -m uvicorn app.main:app --reload

In another terminal, start the frontend:

    cd frontend
    npm install
    npm run dev

Frontend: http://localhost:5173

API documentation: http://127.0.0.1:8000/docs

## Limitations

This is a local MVP, not a production-ready enterprise service.
The small language model may return incorrect or incomplete answers.
Source matching does not guarantee answer relevance.
Chat history is stored in the frontend session only.
Authentication, hybrid retrieval, persistent conversational memory
and cloud deployment are future improvements.
