"""
Tests for weather service.
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from ....core.exceptions import APIError, ConfigurationError, ValidationError
from ....core.http_client import APIResponse
from ..service import WeatherService


class TestWeatherService:
    """Tests for WeatherService class."""

    @pytest.mark.asyncio
    async def test_get_current_weather_success(
        self, weather_service, sample_openweather_current_response
    ):
        """Test successful current weather retrieval."""
        # Mock httpx response
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 200
        mock_httpx_response.json.return_value = sample_openweather_current_response
        mock_httpx_response.raise_for_status.return_value = None

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            result = await weather_service.get_current_weather("London", "GB")

            assert result.location.name == "London"
            assert result.location.country == "GB"
            assert result.temperature.temp == 15.5
            assert result.temperature.feels_like == 14.8
            assert len(result.weather) == 1
            assert result.weather[0].description == "clear sky"

    @pytest.mark.asyncio
    async def test_get_current_weather_no_api_key(self, mock_settings):
        """Test current weather retrieval without API key."""
        mock_settings.openweather_api_key = None

        with patch("weather_mcp.features.weather.service.get_settings", return_value=mock_settings):
            weather_service = WeatherService()

            with pytest.raises(ConfigurationError) as exc_info:
                await weather_service.get_current_weather("London")

            assert "OpenWeatherMap API key not configured" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_current_weather_empty_city(self, weather_service):
        """Test current weather retrieval with empty city name."""
        with pytest.raises(ValidationError) as exc_info:
            await weather_service.get_current_weather("")

        assert "City name is required" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_current_weather_city_not_found(self, weather_service):
        """Test current weather retrieval with city not found."""
        import httpx

        # Mock httpx response for 404 error
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 404
        mock_httpx_response.text = '{"cod":"404","message":"city not found"}'

        # Create an HTTPStatusError to simulate 404
        http_error = httpx.HTTPStatusError(
            "404 Not Found", request=MagicMock(), response=mock_httpx_response
        )
        mock_httpx_response.raise_for_status.side_effect = http_error

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            with pytest.raises(ValidationError) as exc_info:
                await weather_service.get_current_weather("InvalidCity")

            assert "City 'InvalidCity' not found" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_current_weather_invalid_api_key(self, weather_service):
        """Test current weather retrieval with invalid API key."""
        mock_client = AsyncMock()
        mock_client.get.return_value = APIResponse(
            success=False,
            error="Invalid API key",
            status_code=401,
        )

        with patch("weather_mcp.features.weather.service.HTTPClient") as mock_http_client:
            mock_http_client.return_value.__aenter__.return_value = mock_client

            with pytest.raises(ConfigurationError) as exc_info:
                await weather_service.get_current_weather("London")

            assert "Invalid OpenWeatherMap API key" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_weather_forecast_success(
        self, weather_service, sample_openweather_forecast_response
    ):
        """Test successful weather forecast retrieval."""
        # Mock httpx response
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 200
        mock_httpx_response.json.return_value = sample_openweather_forecast_response
        mock_httpx_response.raise_for_status.return_value = None

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            result = await weather_service.get_weather_forecast("London", 2, "GB")

            assert result.location.name == "London"
            assert result.location.country == "GB"
            assert len(result.forecast) == 2
            assert result.forecast[0].temperature.temp == 15.5
            assert result.forecast[0].pop == 0.1

    @pytest.mark.asyncio
    async def test_get_weather_forecast_invalid_days(self, weather_service):
        """Test weather forecast retrieval with invalid days parameter."""
        with pytest.raises(ValidationError) as exc_info:
            await weather_service.get_weather_forecast("London", 10)

        assert "Forecast days must be between 1 and 5" in str(exc_info.value)

        with pytest.raises(ValidationError) as exc_info:
            await weather_service.get_weather_forecast("London", 0)

        assert "Forecast days must be between 1 and 5" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_weather_alerts_success(self, weather_service, sample_nws_alerts_response):
        """Test successful weather alerts retrieval."""
        # Mock httpx response
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 200
        mock_httpx_response.json.return_value = sample_nws_alerts_response
        mock_httpx_response.raise_for_status.return_value = None

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            result = await weather_service.get_weather_alerts("CA")

            assert len(result) == 1
            assert result[0].event == "High Wind Warning"
            assert result[0].sender_name == "NWS Los Angeles/Oxnard CA"
            assert "Strong gusty winds" in result[0].description

    @pytest.mark.asyncio
    async def test_get_weather_alerts_no_alerts(self, weather_service):
        """Test weather alerts retrieval with no active alerts."""
        # Mock httpx response
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 200
        mock_httpx_response.json.return_value = {"type": "FeatureCollection", "features": []}
        mock_httpx_response.raise_for_status.return_value = None

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            result = await weather_service.get_weather_alerts("CA")

            assert len(result) == 0

    @pytest.mark.asyncio
    async def test_get_weather_alerts_invalid_state_code(self, weather_service):
        """Test weather alerts retrieval with invalid state code."""
        with pytest.raises(ValidationError) as exc_info:
            await weather_service.get_weather_alerts("")

        assert "State code must be a 2-letter US state code" in str(exc_info.value)

        with pytest.raises(ValidationError) as exc_info:
            await weather_service.get_weather_alerts("INVALID")

        assert "State code must be a 2-letter US state code" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_get_weather_alerts_api_error(self, weather_service):
        """Test weather alerts retrieval with API error."""
        import httpx

        # Mock httpx response for server error
        mock_httpx_response = MagicMock()
        mock_httpx_response.status_code = 503
        mock_httpx_response.text = '{"error": "Service unavailable"}'

        # Create an HTTPStatusError for server error
        http_error = httpx.HTTPStatusError(
            "503 Service Unavailable", request=MagicMock(), response=mock_httpx_response
        )
        mock_httpx_response.raise_for_status.side_effect = http_error

        # Mock httpx client
        mock_httpx_client = AsyncMock()
        mock_httpx_client.request = AsyncMock(return_value=mock_httpx_response)
        mock_httpx_client.aclose = AsyncMock(return_value=None)

        # Patch httpx.AsyncClient
        with patch("httpx.AsyncClient") as mock_httpx_class:
            mock_httpx_class.return_value = mock_httpx_client

            with pytest.raises(APIError) as exc_info:
                await weather_service.get_weather_alerts("CA")

            assert "HTTP 503" in str(exc_info.value)

    def test_parse_current_weather_invalid_data(self, weather_service):
        """Test parsing invalid current weather data."""
        invalid_data = {"invalid": "data"}

        with pytest.raises(APIError) as exc_info:
            weather_service._parse_current_weather(invalid_data)

        assert "Failed to parse weather data" in str(exc_info.value)

    def test_parse_weather_forecast_invalid_data(self, weather_service):
        """Test parsing invalid weather forecast data."""
        invalid_data = {"invalid": "data"}

        with pytest.raises(APIError) as exc_info:
            weather_service._parse_weather_forecast(invalid_data)

        assert "Failed to parse forecast data" in str(exc_info.value)

    def test_parse_weather_alerts_invalid_data(self, weather_service):
        """Test parsing invalid weather alerts data."""
        # Create data that will cause a KeyError when trying to access required fields
        invalid_data = {
            "features": [
                {
                    "properties": {
                        # Missing required fields like 'onset', 'ends' which will cause KeyError
                        "event": "Test Alert"
                    }
                }
            ]
        }

        with pytest.raises(APIError) as exc_info:
            weather_service._parse_weather_alerts(invalid_data)

        assert "Failed to parse weather alerts data" in str(exc_info.value)
