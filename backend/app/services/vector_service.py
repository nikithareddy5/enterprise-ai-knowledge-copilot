import chromadb

from app.config import CHROMA_DIR
from app.services.embedding_service import generate_embeddings


client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="knowledge_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_document(
    document_id: str,
    filename: str,
    chunks: list[dict]
) -> int:

    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    ids = [
        f"{document_id}_{chunk['chunk_index']}"
        for chunk in chunks
    ]

    metadata = [
        {
            "document_id": document_id,
            "filename": filename,
            "page": chunk["page"],
            "chunk_index": chunk["chunk_index"]
        }
        for chunk in chunks
    ]

    for start in range(0, len(ids), 100):

        end = start + 100

        collection.upsert(
            ids=ids[start:end],
            documents=texts[start:end],
            embeddings=embeddings[start:end],
            metadatas=metadata[start:end]
        )

    return len(chunks)


def delete_document(document_id: str):

    collection.delete(
        where={"document_id": document_id}
    )


def search_documents(
    question: str,
    top_k: int = 5
) -> list[dict]:

    count = collection.count()

    if count == 0:
        return []

    embedding = generate_embeddings(
        [question],
        is_query=True
    )

    results = collection.query(
        query_embeddings=embedding,
        n_results=min(top_k, count),
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    matches = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):

        matches.append({
            "text": text,
            "metadata": metadata,
            "distance": distance
        })

    return matches


def get_chunk_count() -> int:

    return collection.count()
