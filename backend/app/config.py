from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    database_url: str = "postgresql+asyncpg://aerolaw:aerolaw@db:5432/aerolaw"

    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o"
    openai_embedding_model: str = "text-embedding-3-small"

    # Resend
    resend_api_key: str = ""

    # File storage
    upload_dir: str = "/app/uploads"
    max_upload_size_mb: int = 50

    # CORS
    cors_origins: list[str] = ["http://localhost:5173"]

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200

    model_config = {"env_file": ".env"}


settings = Settings()
