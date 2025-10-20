"""Application configuration."""

from typing import Optional
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings."""

    # Application
    APP_NAME: str = "BlogPlatform AI Agent"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"

    # API Keys
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None

    # LLM Configuration
    LLM_PROVIDER: str = "openai"  # openai, anthropic, or custom
    LLM_MODEL: str = "gpt-4-turbo-preview"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2000
    USE_FUNCTION_CALLING: bool = True  # Set to False for models that don't support function calling
    
    # Custom LLM Endpoint (for self-hosted or other providers)
    CUSTOM_LLM_ENDPOINT: Optional[str] = None  # e.g., http://localhost:11434 for Ollama
    CUSTOM_LLM_API_KEY: Optional[str] = None

    # Database
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/blogdb"
    TEST_DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/blogdb_test"

    # JWT Authentication
    SECRET_KEY: str = "change-this-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Vector Database
    CHROMA_PERSIST_DIRECTORY: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "blog_articles"

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"

    @field_validator('USE_FUNCTION_CALLING', mode='before')
    @classmethod
    def parse_bool(cls, v):
        """Parse boolean from string."""
        if isinstance(v, bool):
            return v
        if isinstance(v, str):
            return v.lower() in ('true', '1', 'yes', 'on')
        return bool(v)

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=True)


settings = Settings()
