"""
Configuration management for Weather MCP Server.

Uses Pydantic settings for environment variable configuration.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with validation."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Server configuration
    server_name: str = Field(default="Weather MCP Server", description="Server name")
    version: str = Field(default="1.0.0", description="Server version")
    debug: bool = Field(default=False, description="Enable debug mode")

    # API configuration
    api_timeout: float = Field(
        default=30.0, description="API request timeout in seconds", gt=0, le=300
    )
    max_retries: int = Field(default=3, description="Maximum number of API retries", ge=0, le=10)

    # Weather API keys
    openweather_api_key: str | None = Field(default=None, description="OpenWeatherMap API key")
    weatherapi_key: str | None = Field(default=None, description="WeatherAPI.com API key")

    # Rate limiting
    requests_per_minute: int = Field(
        default=60, description="Requests per minute limit", gt=0, le=1000
    )

    @property
    def has_openweather_key(self) -> bool:
        """Check if OpenWeatherMap API key is configured."""
        return bool(self.openweather_api_key and self.openweather_api_key.strip())

    @property
    def has_weatherapi_key(self) -> bool:
        """Check if WeatherAPI.com key is configured."""
        return bool(self.weatherapi_key and self.weatherapi_key.strip())

    def get_user_agent(self) -> str:
        """Get the user agent string for API requests."""
        return f"{self.server_name.replace(' ', '-')}/{self.version}"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
