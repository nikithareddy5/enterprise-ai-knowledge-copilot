import ollama

from app.config import OLLAMA_HOST, EMBEDDING_MODEL


client = ollama.Client(host=OLLAMA_HOST)


def generate_embeddings(
    texts: list[str],
    is_query: bool = False
) -> list[list[float]]:

    prefix = (
        "search_query: "
        if is_query
        else "search_document: "
    )

    vectors = []

    for start in range(0, len(texts), 8):

        batch = texts[start:start + 8]

        response = client.embed(
            model=EMBEDDING_MODEL,
            input=[prefix + text for text in batch],
            keep_alive="0s"
        )

        vectors.extend(response.embeddings)

    return vectors
