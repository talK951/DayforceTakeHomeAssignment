from pydantic import BaseModel

class Incident(BaseModel):
    id: int
    created_at: str
    environment: str
    service: str
    severity: str
    title: str
    description: str
    resolution_summary: str
    tags: list[str]

class AssistRequest(BaseModel):
    question: str
