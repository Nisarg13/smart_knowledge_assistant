from pydantic import BaseModel

class UploadOut(BaseModel):
    job_id: str
    filename: str
    document_id: str  # ← returned so you can query by this
