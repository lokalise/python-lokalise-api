"""
lokalise.response.expert
~~~~~~~~~~~~~~~~~~~~~~~~

HTTP response parsing and error handling for the Expert API.
"""

import json
from collections.abc import Mapping
from typing import Any, NoReturn, cast

from requests import Response

from ..errors import expert
from .base import BaseResponse


class ApiResponse(BaseResponse):
    """Parsed Expert API response with HTTP metadata."""

    @staticmethod
    def _check_error(response: Response, data: object) -> None:
        if isinstance(data, dict):
            raise_on_error(
                response,
                cast(dict[str, Any], data),
            )
        else:
            raise_on_error(
                response,
                {"_raw_body": response.text},
            )

    @property
    def response_too_big(self) -> bool:
        """Whether the API marked the response as oversized."""
        return "x-response-too-big" in self.headers


def raise_on_error(
    response: Response,
    data: Mapping[str, Any] | None,
) -> None:
    """Raise an exception for an Expert API error."""
    has_error_flag = isinstance(data, Mapping) and "error" in data
    is_error_status = response.status_code >= 400

    if not (is_error_status or has_error_flag):
        return

    status = response.status_code if is_error_status else 400

    request = response.request
    method = getattr(request, "method", None)
    url = getattr(request, "url", None)

    hint = f"{method} {url} failed" if method and url else None

    respond_with_error(
        data if isinstance(data, Mapping) else None,
        status,
        headers=response.headers,
        message_hint=hint,
    )


def respond_with_error(
    data: Mapping[str, Any] | None,
    status_code: int,
    *,
    headers: Mapping[str, str] | None = None,
    message_hint: str | None = None,
) -> NoReturn:
    """Raise an Expert API exception based on the HTTP status code."""
    if data and "_raw_body" in data:
        body_text = data["_raw_body"]
    else:
        body_text = json.dumps(data, ensure_ascii=False) if data is not None else ""

    raise expert.error_from_http(
        status_code,
        message=message_hint,
        headers=headers,
        body_text=body_text,
    )
