from pydantic import BaseModel


class AnalysisDTO(BaseModel):
    summary: str
    action_items: list[str]

