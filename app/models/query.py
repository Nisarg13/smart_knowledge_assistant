from pydantic import BaseModel, Field
from typing import List, Optional

class QueryIn(BaseModel):
    question: str = Field(min_length=3)
    top_k: int = 4
    document_id: Optional[str] = None  # ← pass the uploaded file's UUID (stem)

class SourceChunk(BaseModel):
    text: str
    score: float

class QueryOut(BaseModel):
    answer: str
    sources: List[SourceChunk]
