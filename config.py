"""
Application settings, loaded from environment variables / .env.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_ignore_empty=True)

    # App
    APP_NAME: str = "Portfolio AI Backend"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: str = "http://localhost:3000"
    ADMIN_API_KEY: str = ""

    # Postgres
    POSTGRES_USER: str = "portfolio"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = "portfolio"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_POOL_MIN: int = 1
    POSTGRES_POOL_MAX: int = 10

    # Redis
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: str = ""
    REDIS_MAX_CONNECTIONS: int = 10

    # LLM (all providers go through the OpenAI SDK)
    LLM_PROVIDER: str = "openai"  # openai | groq | ollama
    LLM_MODEL: str = ""
    LLM_TEMPERATURE: float | None = None
    LLM_MAX_TOKENS: int | None = None
    LLM_TIMEOUT: float = 60.0
    LLM_MAX_RETRIES: int = 2
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str | None = None
    GROQ_API_KEY: str = ""
    GROQ_BASE_URL: str | None = None
    OLLAMA_BASE_URL: str | None = None

    # RAG
    EMBEDDING_PROVIDER: str = ""
    EMBEDDING_MODEL: str = ""
    EMBEDDING_API_KEY: str = ""
    EMBEDDING_DIMENSIONS: int = 1536
    RAG_TOP_K: int = 5

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def postgres_dsn(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
