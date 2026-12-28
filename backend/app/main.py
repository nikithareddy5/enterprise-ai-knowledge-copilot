from fastapi import FastAPI

from app.routes import documents

app = FastAPI(
    title="Enterprise AI Knowledge Copilot",
    description="AI-powered document retrieval and question answering",
    version="0.1.0"
)

app.include_router(documents.router)


@app.get("/")
def root():
    return {
        "application": "Enterprise AI Knowledge Copilot",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "knowledge-copilot-api"
    }
