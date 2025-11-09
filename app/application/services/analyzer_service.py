import asyncio

from app import prompts
from app.application.exceptions import (
    AnalysisNotFoundError,
    InvalidTranscriptError,
    LLMServiceError,
)
from app.domain.dto import AnalysisDTO
from app.domain.entities import TranscriptAnalysis
from app.ports.llm import LLm
from app.ports.repository import TranscriptAnalysisRepository


class AnalyzerService:
    def __init__(
        self,
        llm: LLm,
        repository: TranscriptAnalysisRepository,
        *,
        max_concurrency: int,
        llm_timeout: float,
    ) -> None:
        self._llm = llm
        self._repo = repository
        self._max_concurrency = max_concurrency
        self._llm_timeout = llm_timeout

    async def analyze(self, transcript: str) -> TranscriptAnalysis:
        """Analyze a single transcript and persist the result.

        Args:
            transcript: Plain text transcript to analyze.

        Returns:
            The persisted `TranscriptAnalysis` entity.

        Raises:
            InvalidTranscriptError: If the transcript is empty or blank.
            LLMServiceError: On LLM timeout or downstream failure.
        """
        text = (transcript or "").strip()
        if not text:
            raise InvalidTranscriptError("Transcript must be a non-empty string")

        dto = await self._analyze_transcript_async(text)
        return await self._repo.create(dto.summary, dto.action_items)

    async def get_by_id(self, analysis_id: str) -> TranscriptAnalysis:
        """Retrieve a previously created analysis by its identifier.

        Args:
            analysis_id: The analysis identifier.

        Returns:
            The matching `TranscriptAnalysis` entity.

        Raises:
            AnalysisNotFoundError: If no analysis exists for the given ID.
        """
        entity = await self._repo.get(analysis_id)
        if entity is None:
            raise AnalysisNotFoundError(analysis_id)
        return entity

    async def analyze_batch(self, transcripts: list[str]) -> list[TranscriptAnalysis]:
        """Analyze multiple transcripts concurrently and persist results.

        Respects the configured concurrency limit and applies the per-call
        LLM timeout to each transcript analysis.

        Args:
            transcripts: List of non-empty transcript strings.

        Returns:
            A list of persisted `TranscriptAnalysis` entities in input order.

        Raises:
            InvalidTranscriptError: If the list is empty or any item is blank.
            LLMServiceError: If any LLM call fails or times out (fail-fast).
        """
        if not transcripts:
            raise InvalidTranscriptError("Transcripts list must not be empty")

        items = [t.strip() if t else "" for t in transcripts]
        if any(not t for t in items):
            raise InvalidTranscriptError("All transcripts must be non-empty strings")

        semaphore = asyncio.Semaphore(self._max_concurrency)

        async def _run_one(text: str) -> AnalysisDTO:
            async with semaphore:
                return await self._analyze_transcript_async(text)

        try:
            # We are breaking whole batch in case one of the tasks fails,
            # but we could also choose to continue and filter out the failed ones
            dtos = await asyncio.gather(*(_run_one(t) for t in items))

        except LLMServiceError:
            raise
        except Exception as exc:
            raise LLMServiceError(str(exc))

        pairs = [(dto.summary, dto.action_items) for dto in dtos]

        return await self._repo.create_many(pairs)

    async def _analyze_transcript_async(self, text: str) -> AnalysisDTO:
        user_prompt = prompts.RAW_USER_PROMPT.format(transcript=text)
        try:
            async_call = getattr(self._llm, "run_completion_async", None)
            async with asyncio.timeout(self._llm_timeout):
                if callable(async_call):
                    dto: AnalysisDTO = await async_call(
                        prompts.SYSTEM_PROMPT,
                        user_prompt,
                        AnalysisDTO,
                    )
                else:
                    # As run_completion_async isnt defined in the llm interface,
                    # in case we are using a synchronous llm we run the sync method
                    # in a thread so we dont block the event loop
                    dto = await asyncio.to_thread(
                        self._llm.run_completion,
                        prompts.SYSTEM_PROMPT,
                        user_prompt,
                        AnalysisDTO,
                    )
        except asyncio.TimeoutError:
            raise LLMServiceError("LLM service timed out")
        except Exception as exc:
            raise LLMServiceError(str(exc))

        return dto
