from pathlib import Path
from app.utils.parsers import load_text_from_file
from app.utils.chunk_utils import simple_chunk
from app.utils.logging_utils import get_logger
from app.utils.gemini import embed_texts
from app.database.faiss_client import FaissStore

logger = get_logger("embedding_service")

def process_file_embeddings(file_path: str, user_id: str) -> int:
    """
    Parse file → chunk → embed → add to FAISS store under a per-document index.
    Returns the number of chunks indexed.
    """
    text = load_text_from_file(Path(file_path))
    chunks = simple_chunk(text)
    if not chunks:
        logger.warning("No chunks produced for %s", file_path)
        return 0

    embs = embed_texts(chunks)

    doc_id = Path(file_path).stem
    store = FaissStore(user_id, doc_id=doc_id)
    store.add_embeddings(embs, chunks)

    logger.info("Indexed %d chunks for user %s in document %s", len(chunks), user_id, doc_id)
    return len(chunks)
