"""
lokalise.endpoints.vantage.base_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Base endpoint class for the Vantage API.
"""

from lokalise.response.vantage import VantageResponse
from requests import Response

from ..base_endpoint import Endpoint


class BaseVantageEndpoint(Endpoint[VantageResponse]):
    """Base class for Vantage API endpoints."""

    UPDATE_METHOD = "PATCH"

    @staticmethod
    def _build_response(response: Response) -> VantageResponse:
        return VantageResponse(response)
