"""
Tests for weather models.
"""

from datetime import datetime, timezone

from ..models import (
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


class TestWeatherLocation:
    """Tests for WeatherLocation model."""

    def test_weather_location_creation(self):
        """Test WeatherLocation model creation."""
        location = WeatherLocation(
            name="London",
            country="GB",
            state=None,
            lat=51.5074,
            lon=-0.1278,
        )

        assert location.name == "London"
        assert location.country == "GB"
        assert location.state is None
        assert location.lat == 51.5074
        assert location.lon == -0.1278

    def test_weather_location_with_state(self):
        """Test WeatherLocation model with state."""
        location = WeatherLocation(
            name="Los Angeles",
            country="US",
            state="California",
            lat=34.0522,
            lon=-118.2437,
        )

        assert location.name == "Los Angeles"
        assert location.country == "US"
        assert location.state == "California"


class TestWeatherCondition:
    """Tests for WeatherCondition model."""

    def test_weather_condition_creation(self):
        """Test WeatherCondition model creation."""
        condition = WeatherCondition(
            id=800,
            main="Clear",
            description="clear sky",
            icon="01d",
        )

        assert condition.id == 800
        assert condition.main == "Clear"
        assert condition.description == "clear sky"
        assert condition.icon == "01d"

    def test_weather_condition_without_icon(self):
        """Test WeatherCondition model without icon."""
        condition = WeatherCondition(
            id=801,
            main="Clouds",
            description="few clouds",
        )

        assert condition.id == 801
        assert condition.main == "Clouds"
        assert condition.description == "few clouds"
        assert condition.icon is None


class TestTemperatureInfo:
    """Tests for TemperatureInfo model."""

    def test_temperature_info_creation(self):
        """Test TemperatureInfo model creation."""
        temp_info = TemperatureInfo(
            temp=15.5,
            feels_like=14.8,
            temp_min=13.2,
            temp_max=17.1,
            pressure=1013,
            humidity=65,
            sea_level=1013,
            grnd_level=1009,
        )

        assert temp_info.temp == 15.5
        assert temp_info.feels_like == 14.8
        assert temp_info.temp_min == 13.2
        assert temp_info.temp_max == 17.1
        assert temp_info.pressure == 1013
        assert temp_info.humidity == 65

    def test_temperature_info_minimal(self):
        """Test TemperatureInfo model with minimal fields."""
        temp_info = TemperatureInfo(
            temp=20.0,
            feels_like=19.5,
        )

        assert temp_info.temp == 20.0
        assert temp_info.feels_like == 19.5
        assert temp_info.temp_min is None
        assert temp_info.temp_max is None


class TestWindInfo:
    """Tests for WindInfo model."""

    def test_wind_info_creation(self):
        """Test WindInfo model creation."""
        wind_info = WindInfo(
            speed=3.2,
            deg=230,
            gust=5.1,
        )

        assert wind_info.speed == 3.2
        assert wind_info.deg == 230
        assert wind_info.gust == 5.1

    def test_wind_info_minimal(self):
        """Test WindInfo model with minimal fields."""
        wind_info = WindInfo(speed=2.5)

        assert wind_info.speed == 2.5
        assert wind_info.deg is None
        assert wind_info.gust is None


class TestCloudsInfo:
    """Tests for CloudsInfo model."""

    def test_clouds_info_creation(self):
        """Test CloudsInfo model creation."""
        clouds_info = CloudsInfo(all=25)

        assert clouds_info.all == 25


class TestCurrentWeather:
    """Tests for CurrentWeather model."""

    def test_current_weather_creation(self):
        """Test CurrentWeather model creation."""
        location = WeatherLocation(name="London", country="GB")
        condition = WeatherCondition(id=800, main="Clear", description="clear sky")
        temp_info = TemperatureInfo(temp=15.5, feels_like=14.8)
        dt = datetime.now(timezone.utc)

        weather = CurrentWeather(
            location=location,
            weather=[condition],
            temperature=temp_info,
            dt=dt,
        )

        assert weather.location.name == "London"
        assert len(weather.weather) == 1
        assert weather.weather[0].main == "Clear"
        assert weather.temperature.temp == 15.5
        assert weather.dt == dt

    def test_current_weather_format_display(self):
        """Test CurrentWeather format_display method."""
        location = WeatherLocation(name="Test City", country="TC")
        condition = WeatherCondition(id=800, main="Clear", description="clear sky")
        temp_info = TemperatureInfo(temp=22.5, feels_like=21.8, humidity=60, pressure=1015)
        wind_info = WindInfo(speed=3.0, deg=180)
        dt = datetime.now(timezone.utc)

        weather = CurrentWeather(
            location=location,
            weather=[condition],
            temperature=temp_info,
            wind=wind_info,
            visibility=10000,
            dt=dt,
        )

        display = weather.format_display()

        assert "Test City" in display
        assert "22.5°C" in display
        assert "feels like 21.8°C" in display
        assert "Clear Sky" in display
        assert "60%" in display
        assert "1015 hPa" in display
        assert "3.0 m/s" in display
        assert "10.0 km" in display


class TestWeatherAlert:
    """Tests for WeatherAlert model."""

    def test_weather_alert_creation(self):
        """Test WeatherAlert model creation."""
        start_time = datetime(2023, 11, 15, 15, 0, tzinfo=timezone.utc)
        end_time = datetime(2023, 11, 16, 6, 0, tzinfo=timezone.utc)

        alert = WeatherAlert(
            event="High Wind Warning",
            sender_name="NWS Los Angeles/Oxnard CA",
            start=start_time,
            end=end_time,
            description="Strong gusty winds are expected across the mountains.",
            tags=["HIGH WIND WARNING"],
        )

        assert alert.event == "High Wind Warning"
        assert alert.sender_name == "NWS Los Angeles/Oxnard CA"
        assert alert.start == start_time
        assert alert.end == end_time
        assert "Strong gusty winds" in alert.description

    def test_weather_alert_format_display(self):
        """Test WeatherAlert format_display method."""
        start_time = datetime(2023, 11, 15, 15, 0, tzinfo=timezone.utc)
        end_time = datetime(2023, 11, 16, 6, 0, tzinfo=timezone.utc)

        alert = WeatherAlert(
            event="High Wind Warning",
            sender_name="NWS",
            start=start_time,
            end=end_time,
            description="Test description for the alert message.",
        )

        display = alert.format_display()

        assert "High Wind Warning" in display
        assert "NWS" in display
        assert "2023-11-15 15:00" in display
        assert "2023-11-16 06:00" in display
        assert "Test description" in display


class TestWeatherForecast:
    """Tests for WeatherForecast model."""

    def test_weather_forecast_creation(self):
        """Test WeatherForecast model creation."""
        location = WeatherLocation(name="London", country="GB")

        # Create forecast item
        condition = WeatherCondition(id=800, main="Clear", description="clear sky")
        temp_info = TemperatureInfo(temp=15.5, feels_like=14.8)
        dt = datetime.now(timezone.utc)

        forecast_item = ForecastItem(
            dt=dt,
            temperature=temp_info,
            weather=[condition],
            pop=0.1,
        )

        forecast = WeatherForecast(
            location=location,
            forecast=[forecast_item],
        )

        assert forecast.location.name == "London"
        assert len(forecast.forecast) == 1
        assert forecast.forecast[0].temperature.temp == 15.5

    def test_weather_forecast_format_display(self):
        """Test WeatherForecast format_display method."""
        location = WeatherLocation(name="Test City", country="TC")

        # Create multiple forecast items
        items = []
        base_time = datetime(2023, 11, 15, 12, 0, tzinfo=timezone.utc)

        for i in range(3):
            condition = WeatherCondition(id=800 + i, main="Clear", description=f"weather {i}")
            temp_info = TemperatureInfo(temp=20.0 + i, feels_like=19.0 + i)

            item = ForecastItem(
                dt=base_time,
                temperature=temp_info,
                weather=[condition],
                pop=0.1 * i,
            )
            items.append(item)

        forecast = WeatherForecast(location=location, forecast=items)
        display = forecast.format_display(days=2)

        assert "Test City" in display
        assert "20.0°C" in display
        assert "21.0°C" in display
        assert "weather 0" not in display  # Should be title-cased
        assert "Weather 0" in display
