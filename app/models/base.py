from pydantic import BaseModel
from datetime import datetime

class APIMessage(BaseModel):
    message: str

class TimeStamped(BaseModel):
    created_at: datetime | None = None
