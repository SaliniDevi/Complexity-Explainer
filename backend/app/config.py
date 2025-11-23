"""
Configuration management using pydantic-settings.
Validates environment variables and fails fast on missing required values.
"""

from pathlib import Path
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


# Get the backend directory (parent of app directory)
BACKEND_DIR = Path(__file__).parent.parent
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Database Configuration
    database_url: str = Field(
        ...,
        description="PostgreSQL connection string (e.g., postgresql+asyncpg://user:pass@host:port/db)"
    )
    
    # LLM Configuration
    openai_api_key: str = Field(
        ...,
        description="OpenAI API key for LLM integration"
    )
    
    llm_timeout: int = Field(
        default=30,
        description="Timeout for LLM requests in seconds",
        ge=1,
        le=120
    )
    
    # API Configuration
    cors_origins: str = Field(
        default="http://localhost:5173,http://localhost:3000",
        description="Comma-separated list of allowed CORS origins"
    )
    
    api_host: str = Field(
        default="0.0.0.0",
        description="API host address"
    )
    
    api_port: int = Field(
        default=8000,
        description="API port number",
        ge=1,
        le=65535
    )
    
    # Logging Configuration
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)"
    )
    
    # Rate Limiting
    rate_limit_per_minute: int = Field(
        default=100,
        description="Maximum requests per minute per IP",
        ge=1
    )
    
    # Request Limits
    max_code_length: int = Field(
        default=50000,
        description="Maximum code snippet length in characters",
        ge=1
    )
    
    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level is one of the standard levels."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(
                f"log_level must be one of {valid_levels}, got '{v}'"
            )
        return v_upper
    
    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgresql+asyncpg://")):
            raise ValueError(
                "database_url must start with 'postgresql://' or 'postgresql+asyncpg://'"
            )
        return v
    
    def get_cors_origins_list(self) -> list[str]:
        """Parse CORS origins from comma-separated string."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


# Global settings instance
from typing import Optional
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Get or create the global settings instance.
    
    Raises:
        ValidationError: If required environment variables are missing or invalid.
    """
    global _settings
    if _settings is None:
        try:
            _settings = Settings()
        except Exception as e:
            # Provide clear error message for missing/invalid configuration
            error_msg = f"Configuration validation failed: {str(e)}"
            print(f"ERROR: {error_msg}")
            print("\nPlease ensure all required environment variables are set.")
            print("See .env.example for required variables.")
            raise SystemExit(1) from e
    return _settings


def reset_settings() -> None:
    """Reset settings instance (useful for testing)."""
    global _settings
    _settings = None
