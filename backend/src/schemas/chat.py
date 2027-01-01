from typing import List

from pydantic import BaseModel

from src.db_schemas import RetrievedDocument

class ChatResponse(BaseModel):
    project_id: int
    answer: str
    sources: List[RetrievedDocument]
