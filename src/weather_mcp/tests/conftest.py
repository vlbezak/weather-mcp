"""
Pytest configuration and fixtures for Weather MCP Server tests.
"""

from datetime import datetime, timezone
from typing import Any

import pytest

from ..core.config import Settings


@pytest.fixture
def mock_settings():
    """Provide mock settings for testing."""
    return Settings(
        server_name="Test Weather Server",
        version="1.0.0-test",
        debug=True,
        api_timeout=10.0,
        max_retries=1,
        openweather_api_key="test_openweather_key",
        weatherapi_key="test_weatherapi_key",
        requests_per_minute=100,
    )


@pytest.fixture
def sample_openweather_current_response() -> dict[str, Any]:
    """Sample OpenWeatherMap current weather API response."""
    return {
        "coord": {"lon": -0.1257, "lat": 51.5085},
        "weather": [{"id": 800, "main": "Clear", "description": "clear sky", "icon": "01d"}],
        "base": "stations",
        "main": {
            "temp": 15.5,
            "feels_like": 14.8,
            "temp_min": 13.2,
            "temp_max": 17.1,
            "pressure": 1013,
            "humidity": 65,
            "sea_level": 1013,
            "grnd_level": 1009,
        },
        "visibility": 10000,
        "wind": {"speed": 3.2, "deg": 230, "gust": 5.1},
        "clouds": {"all": 0},
        "dt": 1700000000,
        "sys": {
            "type": 2,
            "id": 2075535,
            "country": "GB",
            "sunrise": 1699949123,
            "sunset": 1699981456,
        },
        "timezone": 0,
        "id": 2643743,
        "name": "London",
        "cod": 200,
    }


@pytest.fixture
def sample_openweather_forecast_response() -> dict[str, Any]:
    """Sample OpenWeatherMap forecast API response."""
    return {
        "cod": "200",
        "message": 0,
        "cnt": 8,
        "list": [
            {
                "dt": 1700000000,
                "main": {
                    "temp": 15.5,
                    "feels_like": 14.8,
                    "temp_min": 13.2,
                    "temp_max": 17.1,
                    "pressure": 1013,
                    "humidity": 65,
                },
                "weather": [
                    {"id": 800, "main": "Clear", "description": "clear sky", "icon": "01d"}
                ],
                "clouds": {"all": 0},
                "wind": {"speed": 3.2, "deg": 230, "gust": 5.1},
                "visibility": 10000,
                "pop": 0.1,
                "dt_txt": "2023-11-15 12:00:00",
            },
            {
                "dt": 1700010800,
                "main": {
                    "temp": 12.3,
                    "feels_like": 11.1,
                    "temp_min": 10.5,
                    "temp_max": 12.3,
                    "pressure": 1015,
                    "humidity": 72,
                },
                "weather": [
                    {"id": 801, "main": "Clouds", "description": "few clouds", "icon": "02n"}
                ],
                "clouds": {"all": 20},
                "wind": {"speed": 2.8, "deg": 210},
                "visibility": 10000,
                "pop": 0.2,
                "dt_txt": "2023-11-15 15:00:00",
            },
        ],
        "city": {
            "id": 2643743,
            "name": "London",
            "coord": {"lat": 51.5085, "lon": -0.1257},
            "country": "GB",
            "population": 1000000,
            "timezone": 0,
            "sunrise": 1699949123,
            "sunset": 1699981456,
        },
    }


@pytest.fixture
def sample_nws_alerts_response() -> dict[str, Any]:
    """Sample National Weather Service alerts API response."""
    return {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "id": "NWS-IDP-PROD-123456",
                    "areaDesc": "Los Angeles County",
                    "geocode": {"FIPS6": ["006037"], "UGC": ["CAZ041"]},
                    "affectedZones": ["https://api.weather.gov/zones/forecast/CAZ041"],
                    "references": [],
                    "sent": "2023-11-15T12:00:00-08:00",
                    "effective": "2023-11-15T12:00:00-08:00",
                    "onset": "2023-11-15T15:00:00-08:00",
                    "expires": "2023-11-15T23:59:59-08:00",
                    "ends": "2023-11-16T06:00:00-08:00",
                    "status": "Actual",
                    "messageType": "Alert",
                    "category": "Met",
                    "severity": "Moderate",
                    "certainty": "Likely",
                    "urgency": "Expected",
                    "event": "High Wind Warning",
                    "sender": "w-nws.webmaster@noaa.gov",
                    "senderName": "NWS Los Angeles/Oxnard CA",
                    "headline": "High Wind Warning issued November 15 at 12:00PM PST until November 16 at 6:00AM PST by NWS Los Angeles/Oxnard CA",
                    "description": "Strong gusty winds are expected across the mountains and foothills. Winds may reach 45-65 mph with gusts up to 80 mph in the mountains.",
                    "instruction": "Secure loose outdoor items. Use extra caution when driving.",
                    "response": "Prepare",
                    "parameters": {
                        "AWIPSidentifier": ["NPWLOX"],
                        "WMOidentifier": ["WWUS46 KLOX 151200"],
                        "NWSheadline": [
                            "HIGH WIND WARNING IN EFFECT FROM 3 PM THIS AFTERNOON TO 6 AM PST THURSDAY"
                        ],
                    },
                },
            }
        ],
    }


@pytest.fixture
def mock_datetime():
    """Provide a fixed datetime for testing."""
    return datetime(2023, 11, 15, 12, 0, 0, tzinfo=timezone.utc)


@pytest.fixture
def weather_service(mock_settings):
    """Create a WeatherService instance with mock settings."""
    from ..features.weather.service import WeatherService

    # Create service and directly set the settings to bypass caching issues
    service = WeatherService()
    service.settings = mock_settings
    return service
