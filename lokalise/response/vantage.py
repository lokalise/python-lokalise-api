"""
lokalise.response.vantage
~~~~~~~~~~~~~~~~~~~~~~~~~

HTTP response parsing and error handling for the Vantage API.
"""

from requests import Response

from ..errors.vantage import error_from_response
from .base import BaseResponse


class VantageResponse(BaseResponse):
    """Parsed Vantage API response with HTTP metadata."""

    @staticmethod
    def _check_error(response: Response, data: object) -> None:
        """Raise an exception for a Vantage API HTTP error."""
        if response.status_code >= 400:
            raise error_from_response(
                data,
                status_code=response.status_code,
            )
