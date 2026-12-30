import ollama

from app.config import OLLAMA_HOST, LLM_MODEL
from app.services.vector_service import search_documents

client = ollama.Client(host=OLLAMA_HOST)

NO_ANSWER = "I could not find sufficient information in the uploaded documents."


def answer_question(question: str, top_k: int = 3) -> dict:
    matches = search_documents(question, top_k)

    empty = {
        "question": question,
        "answer": NO_ANSWER,
        "sources": []
    }

    if not matches:
        return empty

    candidates = []

    for match in matches:
        for sentence in match["text"].splitlines():
            sentence = sentence.strip()
            if sentence:
                candidates.append((sentence, match))

    if not candidates:
        return empty

    context = "\n".join(
        f"{i}. {sentence}"
        for i, (sentence, _) in enumerate(candidates, 1)
    )

    prompt = (
        f"Passages:\n{context}\n\n"
        f"Question: {question}\n"
        "Copy the exact passage that answers the question. "
        "If none answers it, return NONE."
    )

    response = client.chat(
        model=LLM_MODEL,
        messages=[{"role": "user", "content": prompt}],
        options={
            "temperature": 0,
            "num_ctx": 4096,
            "num_predict": 250
        },
        keep_alive="0s"
    )

    answer = response.message.content.strip()
    normalized = answer.casefold()

    if not answer or normalized == "none":
        return empty

    for sentence, match in candidates:
        if sentence.casefold() in normalized:
            metadata = match["metadata"]

            return {
                "question": question,
                "answer": sentence + " [Source 1]",
                "sources": [{
                    "source_id": 1,
                    "document_id": metadata["document_id"],
                    "filename": metadata["filename"],
                    "page": metadata["page"],
                    "excerpt": sentence,
                    "distance": match["distance"]
                }]
            }

    return empty
