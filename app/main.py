from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.adapters.openai import OpenAIAdapter
from app.adapters.repositories.memory import InMemoryTranscriptRepository
from app.api import routes
from app.api.error import register_error_handlers
from app.configurations import EnvConfigs


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = EnvConfigs()
    llm = OpenAIAdapter(api_key=settings.OPENAI_API_KEY, model=settings.OPENAI_MODEL)
    repository = InMemoryTranscriptRepository()

    app.state.settings = settings
    app.state.llm = llm
    app.state.repository = repository

    try:
        yield
    finally:
        pass


app = FastAPI(title="Transcript Analyzer API", version="1.0.0", lifespan=lifespan)

app.include_router(routes.router)

register_error_handlers(app)
