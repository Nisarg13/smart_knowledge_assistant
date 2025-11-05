from typing import List, Tuple, Optional
from app.database.faiss_client import FaissStore
from app.utils.gemini import embed_texts, generate_with_gemini

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer strictly using the provided context. "
    "If the answer cannot be derived, say you don't know."
)

def retrieve_and_answer(
    user_id: str,
    question: str,
    top_k: int = 4,
    document_id: Optional[str] = None
) -> tuple[str, list[tuple[str, float]]]:
    q_emb = embed_texts([question])[0]
    store = FaissStore(user_id, doc_id=document_id)
    results: List[Tuple[str, float]] = store.search(q_emb, k=top_k)
    context = "\n\n".join([r[0] for r in results]) if results else "No relevant context found."
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    answer = generate_with_gemini(SYSTEM_PROMPT, user_prompt)
    return answer, results
