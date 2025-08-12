"""
Weather MCP Server - Main application entry point.

A Model Context Protocol server that provides weather information.
"""

import asyncio
import logging

from fastmcp import FastMCP

from .core.config import get_settings
from .core.exceptions import APIError, ConfigurationError, ValidationError
from .features.weather.service import WeatherService

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize settings and MCP server
settings = get_settings()
mcp = FastMCP(settings.server_name)

# Initialize weather service
weather_service = WeatherService()


@mcp.tool()
async def get_current_weather(city: str, country_code: str | None = None) -> str:
    """
    Get current weather information for a specified city.

    Args:
        city: Name of the city (required)
        country_code: Optional ISO country code (e.g., 'US', 'CA', 'GB')

    Returns:
        Formatted current weather information including temperature, conditions, humidity, and more

    Example:
        get_current_weather("London", "GB")
        get_current_weather("New York")
    """
    if not city:
        return "❌ Error: City name is required"

    try:
        weather_data = await weather_service.get_current_weather(city, country_code)
        return weather_data.format_display()

    except ConfigurationError as e:
        return f"⚙️ Configuration Error: {e.message}"

    except ValidationError as e:
        return f"❌ Validation Error: {e.message}"

    except APIError as e:
        return f"🌐 API Error: {e.message}"

    except Exception as e:
        logger.exception(f"Unexpected error in get_current_weather: {e}")
        return f"💥 Unexpected error occurred: {e!s}"


@mcp.tool()
async def get_weather_forecast(city: str, days: int = 5, country_code: str | None = None) -> str:
    """
    Get weather forecast for a specified city.

    Args:
        city: Name of the city (required)
        days: Number of days to forecast (1-5, default: 5)
        country_code: Optional ISO country code (e.g., 'US', 'CA', 'GB')

    Returns:
        Formatted weather forecast showing temperature, conditions, and precipitation chances

    Example:
        get_weather_forecast("Paris", 3, "FR")
        get_weather_forecast("Tokyo")
    """
    if not city:
        return "❌ Error: City name is required"

    if not 1 <= days <= 5:
        return "❌ Error: Forecast days must be between 1 and 5"

    try:
        forecast_data = await weather_service.get_weather_forecast(city, days, country_code)
        return forecast_data.format_display(days)

    except ConfigurationError as e:
        return f"⚙️ Configuration Error: {e.message}"

    except ValidationError as e:
        return f"❌ Validation Error: {e.message}"

    except APIError as e:
        return f"🌐 API Error: {e.message}"

    except Exception as e:
        logger.exception(f"Unexpected error in get_weather_forecast: {e}")
        return f"💥 Unexpected error occurred: {e!s}"


@mcp.tool()
async def get_weather_alerts(state_code: str) -> str:
    """
    Get active weather alerts for a US state from the National Weather Service.

    Args:
        state_code: Two-letter US state code (e.g., 'CA', 'TX', 'FL')

    Returns:
        Formatted list of active weather alerts or message if no alerts

    Note:
        This tool works only for US states and does not require an API key.

    Example:
        get_weather_alerts("CA")
        get_weather_alerts("FL")
    """
    if not state_code:
        return "❌ Error: State code is required"

    try:
        alerts = await weather_service.get_weather_alerts(state_code)

        if not alerts:
            return f"✅ No active weather alerts for {state_code.upper()}"

        result = [f"🚨 Weather alerts for {state_code.upper()}:\n"]
        for i, alert in enumerate(alerts[:5], 1):  # Limit to 5 alerts
            result.append(f"Alert {i}:")
            result.append(alert.format_display())
            result.append("---")

        return "\n".join(result)

    except ValidationError as e:
        return f"❌ Validation Error: {e.message}"

    except APIError as e:
        return f"🌐 API Error: {e.message}"

    except Exception as e:
        logger.exception(f"Unexpected error in get_weather_alerts: {e}")
        return f"💥 Unexpected error occurred: {e!s}"


@mcp.tool()
def get_server_info() -> str:
    """
    Get information about the Weather MCP Server and its configuration.

    Returns:
        Server information including version, available tools, and configuration status
    """
    has_openweather = "✅ Configured" if settings.has_openweather_key else "❌ Not configured"
    has_weatherapi = "✅ Configured" if settings.has_weatherapi_key else "❌ Not configured"

    return f"""
🌤️ {settings.server_name} v{settings.version}

📋 Configuration:
• OpenWeatherMap API Key: {has_openweather}
• WeatherAPI.com Key: {has_weatherapi}
• Request Timeout: {settings.api_timeout}s
• Max Retries: {settings.max_retries}
• Debug Mode: {"✅ Enabled" if settings.debug else "❌ Disabled"}

🛠️ Available Tools:
• get_current_weather(city, country_code?) - Current weather (requires OpenWeather API key)
• get_weather_forecast(city, days?, country_code?) - Weather forecast (requires OpenWeather API key)
• get_weather_alerts(state_code) - US weather alerts (no API key required)
• get_server_info() - This information

⚙️ Environment Variables:
• OPENWEATHER_API_KEY - Required for current weather and forecast
• WEATHERAPI_KEY - Alternative weather API (future feature)
• DEBUG - Enable debug logging (true/false)
• API_TIMEOUT - Request timeout in seconds (default: 30)
• MAX_RETRIES - Maximum retry attempts (default: 3)

🔗 Get API Keys:
• OpenWeatherMap: https://openweathermap.org/api
• WeatherAPI: https://www.weatherapi.com/

📝 Example Usage:
• get_current_weather("London", "GB")
• get_weather_forecast("New York", 3)
• get_weather_alerts("CA")
""".strip()


@mcp.tool()
async def test_api_connection() -> str:
    """
    Test the connection to weather APIs and validate configuration.

    Returns:
        Connection test results and configuration validation
    """
    results = []
    results.append("🔧 Testing Weather MCP Server Configuration...")

    # Test OpenWeatherMap API
    if settings.has_openweather_key:
        try:
            # Test with a known city
            test_weather = await weather_service.get_current_weather("London", "GB")
            results.append("✅ OpenWeatherMap API: Connection successful")
            results.append(
                f"   Sample data: {test_weather.location.name}, {test_weather.temperature.temp}°C"
            )
        except Exception as e:
            results.append(f"❌ OpenWeatherMap API: Connection failed - {e!s}")
    else:
        results.append("⚠️ OpenWeatherMap API: No API key configured")

    # Test National Weather Service API
    try:
        # Test with a known state
        test_alerts = await weather_service.get_weather_alerts("CA")
        results.append("✅ National Weather Service API: Connection successful")
        results.append(f"   Found {len(test_alerts)} active alerts for CA")
    except Exception as e:
        results.append(f"❌ National Weather Service API: Connection failed - {e!s}")

    # Configuration summary
    results.append("\n📊 Configuration Summary:")
    results.append(f"• Server: {settings.server_name} v{settings.version}")
    results.append(f"• Timeout: {settings.api_timeout}s")
    results.append(f"• Max Retries: {settings.max_retries}")
    results.append(f"• Debug Mode: {settings.debug}")

    return "\n".join(results)


async def main() -> None:
    """Run the Weather MCP Server."""
    logger.info(f"Starting {settings.server_name} v{settings.version}")
    logger.info(f"Debug mode: {settings.debug}")
    logger.info(
        f"OpenWeather API key: {'Configured' if settings.has_openweather_key else 'Not configured'}"
    )

    try:
        # Run the MCP server
        await mcp.run_async(transport="stdio")
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
