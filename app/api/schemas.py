from pydantic import BaseModel


class AnalyzeResponse(BaseModel):
    id: str
    summary: str
    action_items: list[str]


class BatchAnalyzeRequest(BaseModel):
    transcripts: list[str]


class BatchAnalyzeResponse(BaseModel):
    items: list[AnalyzeResponse]

