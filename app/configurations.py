import pydantic_settings


class EnvConfigs(pydantic_settings.BaseSettings):
    model_config = pydantic_settings.SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    # OpenAI settings
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-4o-2024-08-06"

    # Analysis settings
    MAX_BATCH_CONCURRENCY: int = 5
    LLM_TIMEOUT_SECONDS: float = 45.0
