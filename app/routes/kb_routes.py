from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from celery.result import AsyncResult
from pathlib import Path
from app.background.tasks import celery_app, create_embeddings_task
from app.deps import get_current_user
from app.models.kb import UploadOut
from app.services.file_service import save_upload

router = APIRouter(prefix="/kb", tags=["knowledge-base"])

@router.get("/job/{job_id}")
def job_status(job_id: str):
    r = AsyncResult(job_id, app=celery_app)
    return {
        "id": job_id,
        "ready": r.ready(),
        "successful": r.successful(),
        "result": r.result if r.ready() else None
    }

@router.post("/upload", response_model=UploadOut)
async def upload_kb(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    """
    Upload a file and schedule embeddings creation in background.
    Returns job id and the document_id (use this in /rag/query).
    """
    try:
        path = save_upload(file, user_id)
        doc_id = Path(path).stem
        result = create_embeddings_task.delay(path, user_id)
        return UploadOut(job_id=result.id, filename=file.filename, document_id=doc_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
