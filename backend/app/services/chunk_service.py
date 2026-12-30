from app.config import CHUNK_SIZE, CHUNK_OVERLAP


def chunk_pages(pages: list[dict]) -> list[dict]:

    chunks = []

    for page in pages:

        text = page["text"]
        start = 0

        while start < len(text):

            end = min(start + CHUNK_SIZE, len(text))

            chunk = text[start:end].strip()

            if chunk:
                chunks.append({
                    "chunk_index": len(chunks),
                    "page": page["page"],
                    "text": chunk
                })

            if end == len(text):
                break

            start = end - CHUNK_OVERLAP

    return chunks
