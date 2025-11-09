class InvalidTranscriptError(Exception):
    def __init__(self, detail: str = "Invalid transcript") -> None:
        super().__init__(detail)
        self.detail = detail


class AnalysisNotFoundError(Exception):
    def __init__(self, analysis_id: str) -> None:
        super().__init__(f"Analysis '{analysis_id}' not found")
        self.analysis_id = analysis_id
        self.detail = f"Analysis '{analysis_id}' not found"


class LLMServiceError(Exception):
    def __init__(self, detail: str = "LLM service unavailable") -> None:
        super().__init__(detail)
        self.detail = detail

