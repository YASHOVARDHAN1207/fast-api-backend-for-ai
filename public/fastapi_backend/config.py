"""Configuration settings for the FastAPI microservice"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/voice_bot_db"

    # API Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:8000"]

    # AI Service
    AI_SERVICE_TIMEOUT: float = 5.0
    AI_SERVICE_FAILURE_RATE: float = 0.25  # 25% failure rate for testing
    AI_SERVICE_LATENCY_MIN: float = 1.0
    AI_SERVICE_LATENCY_MAX: float = 3.0

    # Retry Configuration
    MAX_RETRIES: int = 3
    INITIAL_BACKOFF: float = 0.5  # seconds
    MAX_BACKOFF: float = 30.0  # seconds
    BACKOFF_MULTIPLIER: float = 2.0

    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30  # seconds

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
