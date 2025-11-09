from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from app.application.exceptions import (
    AnalysisNotFoundError,
    InvalidTranscriptError,
    LLMServiceError,
)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(InvalidTranscriptError)
    async def _invalid_transcript_handler(_, exc: InvalidTranscriptError):
        return JSONResponse(status_code=400, content={"detail": exc.detail})

    @app.exception_handler(AnalysisNotFoundError)
    async def _not_found_handler(_, exc: AnalysisNotFoundError):
        return JSONResponse(status_code=404, content={"detail": exc.detail})

    @app.exception_handler(LLMServiceError)
    async def _llm_error_handler(_, exc: LLMServiceError):
        return JSONResponse(status_code=502, content={"detail": exc.detail})

