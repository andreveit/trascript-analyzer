from pydantic import BaseModel


class TranscriptAnalysis(BaseModel):
    id: str
    summary: str
    action_items: list[str]

