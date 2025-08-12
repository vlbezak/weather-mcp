"""
Weather service for fetching weather data from various APIs.
"""

import logging
from datetime import datetime, timezone

from ...core.config import get_settings
from ...core.exceptions import APIError, ConfigurationError, ValidationError
from ...core.http_client import HTTPClient
from .models import (
    CloudsInfo,
    CurrentWeather,
    ForecastItem,
    TemperatureInfo,
    WeatherAlert,
    WeatherCondition,
    WeatherForecast,
    WeatherLocation,
    WindInfo,
)

logger = logging.getLogger(__name__)


class WeatherService:
    """Service for weather data operations."""

    def __init__(self):
        self.settings = get_settings()
        self.openweather_base_url = "https://api.openweathermap.org/data/2.5"
        self.nws_base_url = "https://api.weather.gov"

    async def get_current_weather(
        self, city: str, country_code: str | None = None
    ) -> CurrentWeather:
        """
        Get current weather for a city using OpenWeatherMap API.

        Args:
            city: Name of the city
            country_code: Optional ISO country code

        Returns:
            CurrentWeather object with weather data

        Raises:
            ConfigurationError: If API key is not configured
            ValidationError: If city name is invalid
            APIError: If API request fails
        """
        if not self.settings.has_openweather_key:
            raise ConfigurationError(
                "OpenWeatherMap API key not configured. "
                "Please set OPENWEATHER_API_KEY environment variable."
            )

        if not city or not city.strip():
            raise ValidationError("City name is required and cannot be empty")

        # Build location query
        location_query = city.strip()
        if country_code:
            location_query += f",{country_code.upper()}"

        params = {
            "q": location_query,
            "appid": self.settings.openweather_api_key,
            "units": "metric",
        }

        async with HTTPClient() as client:
            response = await client.get(f"{self.openweather_base_url}/weather", params=params)

            if not response.success:
                if response.status_code == 404:
                    raise ValidationError(f"City '{city}' not found")
                elif response.status_code == 401:
                    raise ConfigurationError("Invalid OpenWeatherMap API key")
                else:
                    raise APIError(f"Weather API request failed: {response.error}")

            return self._parse_current_weather(response.data)

    async def get_weather_forecast(
        self, city: str, days: int = 5, country_code: str | None = None
    ) -> WeatherForecast:
        """
        Get weather forecast for a city.

        Args:
            city: Name of the city
            days: Number of days to forecast (1-5)
            country_code: Optional ISO country code

        Returns:
            WeatherForecast object with forecast data

        Raises:
            ConfigurationError: If API key is not configured
            ValidationError: If parameters are invalid
            APIError: If API request fails
        """
        if not self.settings.has_openweather_key:
            raise ConfigurationError(
                "OpenWeatherMap API key not configured. "
                "Please set OPENWEATHER_API_KEY environment variable."
            )

        if not city or not city.strip():
            raise ValidationError("City name is required and cannot be empty")

        if not 1 <= days <= 5:
            raise ValidationError("Forecast days must be between 1 and 5")

        # Build location query
        location_query = city.strip()
        if country_code:
            location_query += f",{country_code.upper()}"

        # OpenWeather provides forecasts in 3-hour intervals
        # 8 forecasts per day, so we calculate the count
        forecast_count = days * 8

        params = {
            "q": location_query,
            "appid": self.settings.openweather_api_key,
            "units": "metric",
            "cnt": min(forecast_count, 40),  # API limit is 40 items
        }

        async with HTTPClient() as client:
            response = await client.get(f"{self.openweather_base_url}/forecast", params=params)

            if not response.success:
                if response.status_code == 404:
                    raise ValidationError(f"City '{city}' not found")
                elif response.status_code == 401:
                    raise ConfigurationError("Invalid OpenWeatherMap API key")
                else:
                    raise APIError(f"Weather API request failed: {response.error}")

            return self._parse_weather_forecast(response.data)

    async def get_weather_alerts(self, state_code: str) -> list[WeatherAlert]:
        """
        Get weather alerts for a US state from National Weather Service.

        Args:
            state_code: Two-letter US state code (e.g., 'CA', 'TX')

        Returns:
            List of WeatherAlert objects

        Raises:
            ValidationError: If state code is invalid
            APIError: If API request fails
        """
        if not state_code or len(state_code.strip()) != 2:
            raise ValidationError("State code must be a 2-letter US state code")

        state_code = state_code.upper().strip()

        async with HTTPClient() as client:
            response = await client.get(f"{self.nws_base_url}/alerts/active/area/{state_code}")

            if not response.success:
                if response.status_code == 404:
                    raise ValidationError(f"Invalid state code: {state_code}")
                else:
                    raise APIError(f"Weather alerts API request failed: {response.error}")

            return self._parse_weather_alerts(response.data)

    def _parse_current_weather(self, data: dict) -> CurrentWeather:
        """Parse OpenWeatherMap current weather response."""
        try:
            # Parse location
            location = WeatherLocation(
                name=data["name"],
                country=data["sys"]["country"],
                lat=data["coord"]["lat"],
                lon=data["coord"]["lon"],
            )

            # Parse weather conditions
            weather_conditions = [
                WeatherCondition(
                    id=w["id"],
                    main=w["main"],
                    description=w["description"],
                    icon=w.get("icon"),
                )
                for w in data["weather"]
            ]

            # Parse temperature info
            main_data = data["main"]
            temperature = TemperatureInfo(
                temp=main_data["temp"],
                feels_like=main_data["feels_like"],
                temp_min=main_data.get("temp_min"),
                temp_max=main_data.get("temp_max"),
                pressure=main_data.get("pressure"),
                humidity=main_data.get("humidity"),
                sea_level=main_data.get("sea_level"),
                grnd_level=main_data.get("grnd_level"),
            )

            # Parse wind info
            wind_data = data.get("wind")
            wind = None
            if wind_data:
                wind = WindInfo(
                    speed=wind_data["speed"],
                    deg=wind_data.get("deg"),
                    gust=wind_data.get("gust"),
                )

            # Parse clouds info
            clouds_data = data.get("clouds")
            clouds = None
            if clouds_data:
                clouds = CloudsInfo(all=clouds_data["all"])

            # Parse timestamp
            dt = datetime.fromtimestamp(data["dt"], timezone.utc)

            return CurrentWeather(
                location=location,
                weather=weather_conditions,
                temperature=temperature,
                wind=wind,
                clouds=clouds,
                visibility=data.get("visibility"),
                dt=dt,
                timezone=data.get("timezone"),
            )

        except (KeyError, ValueError, TypeError) as e:
            logger.error(f"Error parsing current weather data: {e}")
            raise APIError(f"Failed to parse weather data: {e!s}") from e

    def _parse_weather_forecast(self, data: dict) -> WeatherForecast:
        """Parse OpenWeatherMap forecast response."""
        try:
            # Parse location
            city_data = data["city"]
            location = WeatherLocation(
                name=city_data["name"],
                country=city_data["country"],
                lat=city_data["coord"]["lat"],
                lon=city_data["coord"]["lon"],
            )

            # Parse forecast items
            forecast_items = []
            for item_data in data["list"]:
                # Parse weather conditions
                weather_conditions = [
                    WeatherCondition(
                        id=w["id"],
                        main=w["main"],
                        description=w["description"],
                        icon=w.get("icon"),
                    )
                    for w in item_data["weather"]
                ]

                # Parse temperature info
                main_data = item_data["main"]
                temperature = TemperatureInfo(
                    temp=main_data["temp"],
                    feels_like=main_data["feels_like"],
                    temp_min=main_data.get("temp_min"),
                    temp_max=main_data.get("temp_max"),
                    pressure=main_data.get("pressure"),
                    humidity=main_data.get("humidity"),
                    sea_level=main_data.get("sea_level"),
                    grnd_level=main_data.get("grnd_level"),
                )

                # Parse wind info
                wind_data = item_data.get("wind")
                wind = None
                if wind_data:
                    wind = WindInfo(
                        speed=wind_data["speed"],
                        deg=wind_data.get("deg"),
                        gust=wind_data.get("gust"),
                    )

                # Parse clouds info
                clouds_data = item_data.get("clouds")
                clouds = None
                if clouds_data:
                    clouds = CloudsInfo(all=clouds_data["all"])

                # Parse timestamp and probability of precipitation
                dt = datetime.fromtimestamp(item_data["dt"], timezone.utc)
                pop = item_data.get("pop", 0)

                forecast_item = ForecastItem(
                    dt=dt,
                    temperature=temperature,
                    weather=weather_conditions,
                    wind=wind,
                    clouds=clouds,
                    pop=pop,
                )
                forecast_items.append(forecast_item)

            return WeatherForecast(location=location, forecast=forecast_items)

        except (KeyError, ValueError, TypeError) as e:
            logger.error(f"Error parsing forecast data: {e}")
            raise APIError(f"Failed to parse forecast data: {e!s}") from e

    def _parse_weather_alerts(self, data: dict) -> list[WeatherAlert]:
        """Parse National Weather Service alerts response."""
        try:
            alerts = []
            features = data.get("features", [])

            for feature in features:
                props = feature.get("properties", {})

                # Parse timestamps
                start_time = datetime.fromisoformat(props["onset"].replace("Z", "+00:00"))
                end_time = datetime.fromisoformat(props["ends"].replace("Z", "+00:00"))

                alert = WeatherAlert(
                    event=props.get("event", "Weather Alert"),
                    sender_name=props.get("senderName", "National Weather Service"),
                    start=start_time,
                    end=end_time,
                    description=props.get("description", "No description available"),
                    tags=props.get("parameters", {}).get("NWSheadline", []),
                )
                alerts.append(alert)

            return alerts

        except (KeyError, ValueError, TypeError) as e:
            logger.error(f"Error parsing weather alerts data: {e}")
            raise APIError(f"Failed to parse weather alerts data: {e!s}") from e
