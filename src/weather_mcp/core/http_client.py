"""
HTTP client for Weather MCP Server with robust error handling.
"""

import logging
from typing import Any

import httpx
from pydantic import BaseModel

from .config import get_settings
from .exceptions import APIError, TimeoutError

logger = logging.getLogger(__name__)


class APIResponse(BaseModel):
    """Structured API response."""

    success: bool
    data: dict[str, Any] | None = None
    error: str | None = None
    status_code: int | None = None


class HTTPClient:
    """HTTP client with comprehensive error handling."""

    def __init__(self):
        self.settings = get_settings()
        self.client = httpx.AsyncClient(
            timeout=self.settings.api_timeout,
            headers={"User-Agent": self.settings.get_user_agent()},
        )

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.client.aclose()

    async def get(
        self,
        url: str,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> APIResponse:
        """
        Make a GET request with error handling.

        Args:
            url: The API endpoint URL
            params: Optional query parameters
            headers: Optional additional headers

        Returns:
            APIResponse with success status and data/error info

        Raises:
            TimeoutError: If request times out
            APIError: For HTTP errors
        """
        return await self._request("GET", url, params=params, headers=headers)

    async def post(
        self,
        url: str,
        json_data: dict[str, Any] | None = None,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> APIResponse:
        """
        Make a POST request with error handling.

        Args:
            url: The API endpoint URL
            json_data: Optional JSON payload
            params: Optional query parameters
            headers: Optional additional headers

        Returns:
            APIResponse with success status and data/error info
        """
        return await self._request("POST", url, json_data=json_data, params=params, headers=headers)

    async def _request(
        self,
        method: str,
        url: str,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> APIResponse:
        """
        Make an HTTP request with comprehensive error handling.

        Args:
            method: HTTP method (GET, POST, etc.)
            url: The API endpoint URL
            params: Optional query parameters
            json_data: Optional JSON payload
            headers: Optional additional headers

        Returns:
            APIResponse with success status and data/error info
        """
        request_headers = {"Accept": "application/json"}
        if headers:
            request_headers.update(headers)

        logger.debug(f"Making {method} request to {url}")

        try:
            response = await self.client.request(
                method=method,
                url=url,
                headers=request_headers,
                params=params,
                json=json_data,
            )

            response.raise_for_status()

            # Try to parse JSON response
            try:
                data = response.json()
            except ValueError:
                # If not JSON, return text content
                data = {"content": response.text}

            logger.debug(f"Request successful: {response.status_code}")
            return APIResponse(success=True, data=data, status_code=response.status_code)

        except httpx.TimeoutException as e:
            error_msg = f"Request timed out after {self.settings.api_timeout} seconds"
            logger.error(error_msg)
            raise TimeoutError(error_msg) from e

        except httpx.RequestError as e:
            error_msg = f"Request error: {e!s}"
            logger.error(error_msg)
            return APIResponse(success=False, error=error_msg)

        except httpx.HTTPStatusError as e:
            error_msg = f"HTTP {e.response.status_code}: {e.response.text}"
            logger.error(error_msg)

            # Return structured response for non-critical HTTP errors
            if e.response.status_code < 500:
                return APIResponse(
                    success=False, error=error_msg, status_code=e.response.status_code
                )
            else:
                # Raise for server errors
                raise APIError(error_msg, status_code=e.response.status_code) from e

        except Exception as e:
            error_msg = f"Unexpected error: {e!s}"
            logger.exception(error_msg)
            return APIResponse(success=False, error=error_msg)
