from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_service
from app.api.schemas import (
    AnalyzeResponse,
    BatchAnalyzeRequest,
    BatchAnalyzeResponse,
)
from app.application.services.analyzer_service import AnalyzerService

router = APIRouter(prefix="/analyses")

ServiceDep = Annotated[AnalyzerService, Depends(get_service)]


@router.get(
    "/analyze",
    response_model=AnalyzeResponse,
    summary="Analyze a transcript",
)
async def analyze(
    service: ServiceDep,
    transcript: str = Query(
        ...,
        description="Plain text transcript to analyze",
        min_length=1,
    ),
):
    entity = await service.analyze(transcript)
    return AnalyzeResponse(
        id=entity.id,
        summary=entity.summary,
        action_items=entity.action_items,
    )


@router.get(
    "/{analysis_id}",
    response_model=AnalyzeResponse,
    summary="Get analysis by ID",
)
async def get_analysis(
    analysis_id: str,
    service: ServiceDep,
):
    # Note: This endpoint and the repository are async even with an
    # in‑memory store to avoid threadpool hops that FastAPI uses for
    # sync endpoitns, and allow us to switch to a real async DB
    # without changing signatures.
    entity = await service.get_by_id(analysis_id)
    return AnalyzeResponse(
        id=entity.id,
        summary=entity.summary,
        action_items=entity.action_items,
    )


@router.post(
    "/analyze/batch",
    response_model=BatchAnalyzeResponse,
    summary="Analyze multiple transcripts",
)
async def analyze_batch(
    payload: BatchAnalyzeRequest,
    service: ServiceDep,
):
    entities = await service.analyze_batch(payload.transcripts)
    return BatchAnalyzeResponse(
        items=[
            AnalyzeResponse(
                id=e.id,
                summary=e.summary,
                action_items=e.action_items,
            )
            for e in entities
        ]
    )
