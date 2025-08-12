"""
Custom exceptions for Weather MCP Server.
"""


class WeatherMCPError(Exception):
    """Base exception for Weather MCP Server."""

    def __init__(self, message: str, error_code: str | None = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)


class APIError(WeatherMCPError):
    """Exception for API-related errors."""

    def __init__(self, message: str, status_code: int | None = None, error_code: str | None = None):
        self.status_code = status_code
        super().__init__(message, error_code)


class ConfigurationError(WeatherMCPError):
    """Exception for configuration-related errors."""

    pass


class ValidationError(WeatherMCPError):
    """Exception for input validation errors."""

    pass


class TimeoutError(WeatherMCPError):
    """Exception for timeout errors."""

    pass


class RateLimitError(APIError):
    """Exception for rate limit errors."""

    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, status_code=429, error_code="RATE_LIMIT_EXCEEDED")
