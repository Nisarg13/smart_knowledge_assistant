from celery import Celery
from app.config import settings
from app.services.embedding_service import process_file_embeddings

celery_app = Celery("ska_worker", broker=settings.REDIS_URL, backend=settings.REDIS_URL)

@celery_app.task(name="create_embeddings")
def create_embeddings_task(file_path: str, user_id: str) -> int:
    return process_file_embeddings(file_path, user_id)

