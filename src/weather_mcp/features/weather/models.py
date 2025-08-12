"""
Weather data models using Pydantic.
"""

from datetime import datetime

from pydantic import BaseModel, Field


class WeatherCondition(BaseModel):
    """Weather condition information."""

    id: int = Field(description="Weather condition ID")
    main: str = Field(description="Group of weather parameters")
    description: str = Field(description="Weather condition description")
    icon: str | None = Field(default=None, description="Weather icon ID")


class TemperatureInfo(BaseModel):
    """Temperature information."""

    temp: float = Field(description="Temperature")
    feels_like: float = Field(description="Human perception of temperature")
    temp_min: float | None = Field(default=None, description="Minimum temperature")
    temp_max: float | None = Field(default=None, description="Maximum temperature")
    pressure: int | None = Field(default=None, description="Atmospheric pressure")
    humidity: int | None = Field(default=None, description="Humidity percentage")
    sea_level: int | None = Field(default=None, description="Sea level pressure")
    grnd_level: int | None = Field(default=None, description="Ground level pressure")


class WindInfo(BaseModel):
    """Wind information."""

    speed: float = Field(description="Wind speed")
    deg: int | None = Field(default=None, description="Wind direction in degrees")
    gust: float | None = Field(default=None, description="Wind gust speed")


class CloudsInfo(BaseModel):
    """Cloud information."""

    all: int = Field(description="Cloudiness percentage")


class WeatherLocation(BaseModel):
    """Location information."""

    name: str = Field(description="Location name")
    country: str = Field(description="Country code")
    state: str | None = Field(default=None, description="State/region")
    lat: float | None = Field(default=None, description="Latitude")
    lon: float | None = Field(default=None, description="Longitude")


class CurrentWeather(BaseModel):
    """Current weather data."""

    location: WeatherLocation = Field(description="Location information")
    weather: list[WeatherCondition] = Field(description="Weather conditions")
    temperature: TemperatureInfo = Field(description="Temperature information")
    wind: WindInfo | None = Field(default=None, description="Wind information")
    clouds: CloudsInfo | None = Field(default=None, description="Cloud information")
    visibility: int | None = Field(default=None, description="Visibility in meters")
    dt: datetime = Field(description="Data timestamp")
    timezone: int | None = Field(default=None, description="Timezone offset")

    def format_display(self) -> str:
        """Format weather data for display."""
        primary_weather = self.weather[0] if self.weather else None

        result = [
            f"🌤️ Weather in {self.location.name}",
            f"🌡️ Temperature: {self.temperature.temp}°C "
            f"(feels like {self.temperature.feels_like}°C)",
        ]

        if primary_weather:
            result.append(f"🌦️ Condition: {primary_weather.description.title()}")

        if self.temperature.humidity:
            result.append(f"💧 Humidity: {self.temperature.humidity}%")

        if self.temperature.pressure:
            result.append(f"📊 Pressure: {self.temperature.pressure} hPa")

        if self.wind:
            wind_info = f"💨 Wind: {self.wind.speed} m/s"
            if self.wind.deg is not None:
                wind_info += f" ({self.wind.deg}°)"
            result.append(wind_info)

        if self.visibility:
            result.append(f"👁️ Visibility: {self.visibility / 1000:.1f} km")

        return "\n".join(result)


class ForecastItem(BaseModel):
    """Weather forecast item."""

    dt: datetime = Field(description="Forecast timestamp")
    temperature: TemperatureInfo = Field(description="Temperature information")
    weather: list[WeatherCondition] = Field(description="Weather conditions")
    wind: WindInfo | None = Field(default=None, description="Wind information")
    clouds: CloudsInfo | None = Field(default=None, description="Cloud information")
    pop: float | None = Field(default=None, description="Probability of precipitation")


class WeatherForecast(BaseModel):
    """Weather forecast data."""

    location: WeatherLocation = Field(description="Location information")
    forecast: list[ForecastItem] = Field(description="Forecast items")

    def format_display(self, days: int = 5) -> str:
        """Format forecast data for display."""
        result = [f"📅 Weather forecast for {self.location.name}:"]

        for displayed_days, item in enumerate(self.forecast):
            if displayed_days >= days:
                break

            primary_weather = item.weather[0] if item.weather else None
            date_str = item.dt.strftime("%Y-%m-%d %H:%M")

            forecast_line = [
                f"\n📍 {date_str}",
                f"🌡️ {item.temperature.temp}°C",
            ]

            if primary_weather:
                forecast_line.append(f"🌦️ {primary_weather.description.title()}")

            if item.pop is not None:
                forecast_line.append(f"☔ {item.pop * 100:.0f}% chance of rain")

            result.append(" | ".join(forecast_line))

        return "\n".join(result)


class WeatherAlert(BaseModel):
    """Weather alert information."""

    event: str = Field(description="Alert event type")
    sender_name: str = Field(description="Alert sender")
    start: datetime = Field(description="Alert start time")
    end: datetime = Field(description="Alert end time")
    description: str = Field(description="Alert description")
    tags: list[str] = Field(default_factory=list, description="Alert tags")

    def format_display(self) -> str:
        """Format alert for display."""
        return f"""
🚨 {self.event}
📢 Sender: {self.sender_name}
⏰ {self.start.strftime("%Y-%m-%d %H:%M")} - {self.end.strftime("%Y-%m-%d %H:%M")}
📝 {self.description[:200]}{"..." if len(self.description) > 200 else ""}
""".strip()
