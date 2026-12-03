"""
lokalise.response.base
~~~~~~~~~~~~~~~~~~~~~~

Base HTTP response parsing.
"""

from abc import ABC, abstractmethod
from typing import Any, cast

from requests import Response
from requests.structures import CaseInsensitiveDict


class BaseResponse(dict[str, Any], ABC):
    """Base parsed API response with HTTP metadata."""

    def __init__(self, response: Response) -> None:
        try:
            raw_data: object = response.json()
        except ValueError:
            raw_data = {"_raw_body": response.text}

        self._check_error(response, raw_data)

        if raw_data is None and response.status_code == 202:
            raw_data = {}

        if not isinstance(raw_data, dict):
            raise TypeError("Expected API response JSON to be an object")

        data = cast(dict[str, Any], raw_data)

        super().__init__(data)

        self.status_code = response.status_code
        self.headers = CaseInsensitiveDict(response.headers)

    @staticmethod
    @abstractmethod
    def _check_error(response: Response, data: object) -> None:
        """Raise an API-specific exception when appropriate."""
