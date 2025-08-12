"""
Conftest for weather feature tests.

This imports fixtures from the global conftest to make them available to weather service tests.
"""

# Import all fixtures from the main conftest
from ....tests.conftest import (
    mock_datetime,
    mock_settings,
    sample_nws_alerts_response,
    sample_openweather_current_response,
    sample_openweather_forecast_response,
    weather_service,
)

__all__ = [
    "mock_datetime",
    "mock_settings",
    "sample_nws_alerts_response",
    "sample_openweather_current_response",
    "sample_openweather_forecast_response",
    "weather_service",
]
