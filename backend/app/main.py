from fastapi import FastAPI

from app.routes import documents, chat

app = FastAPI(
    title="Enterprise AI Knowledge Copilot",
    description="AI-powered enterprise document question answering",
    version="0.2.0"
)

app.include_router(documents.router)
app.include_router(chat.router)


@app.get("/")
def root():
    return {
        "application": "Enterprise AI Knowledge Copilot",
        "version": "0.2.0",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "knowledge-copilot-api"
    }
