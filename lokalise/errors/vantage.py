"""
lokalise.errors.vantage
~~~~~~~~~~~~~~~~~~~~~~

Defines exception classes and error parsing for the Vantage API.
"""

import json
from collections.abc import Sequence
from typing import Any, cast

from .base import ClientError

_VALIDATION_ERROR_FIELDS = (
    "keyword",
    "instancePath",
    "schemaPath",
)


class VantageError(ClientError):
    """Represents an error returned by the Vantage API."""

    def __init__(
        self,
        message: str,
        *,
        code: str,
        details: dict[str, Any] | None = None,
        status_code: int | None = None,
    ) -> None:
        super().__init__(message)

        self.message = message
        self.code = code
        self.details = details
        self.status_code = status_code
        self.validation_errors = self._extract_validation_errors()

    def detailed_message(self) -> str:
        """Return the error message with its code and details."""
        result = f"{self.message} (Code: {self.code})"

        if self.details is not None:
            result += f" | Details: " f"{json.dumps(self.details, ensure_ascii=False)}"

        return result

    def _extract_validation_errors(self) -> list[dict[str, Any]] | None:
        if self.code.casefold() != "validation_error":
            return None

        if self.details is None:
            return None

        raw_errors: object = self.details.get("error")

        if not isinstance(raw_errors, list):
            return None

        issues = cast(list[object], raw_errors)

        return [
            issue
            for value in issues
            if (issue := _as_object(value)) is not None and _has_validation_fields(issue)
        ]


class AggregateError(VantageError):
    """Represents multiple errors returned in a single response."""

    def __init__(
        self,
        errors: Sequence[VantageError],
        *,
        status_code: int,
    ) -> None:
        self.errors = tuple(errors)

        super().__init__(
            f"Vantage API returned {len(self.errors)} error(s)",
            code="multiple_errors",
            status_code=status_code,
        )


def error_from_response(
    body: object,
    *,
    status_code: int,
) -> VantageError:
    """Create an exception from a Vantage API response."""
    data = _as_object(body)

    if data is not None:
        raw_errors: object = data.get("errors")

        if isinstance(raw_errors, list):
            errors = [
                error
                for item in cast(list[object], raw_errors)
                if (error := _parse_error(item, status_code)) is not None
            ]

            if errors:
                return AggregateError(errors, status_code=status_code)

        error = _parse_error(data, status_code)

        if error is not None:
            return error

    return _generic_error(status_code)


def _parse_error(
    value: object,
    status_code: int,
) -> VantageError | None:
    data = _as_object(value)

    if data is None:
        return None

    message = data.get("message")
    code = data.get("errorCode")

    if not isinstance(message, str) or not isinstance(code, str):
        return None

    return VantageError(
        message,
        code=code,
        details=_as_object(data.get("details")),
        status_code=status_code,
    )


def _generic_error(status_code: int) -> VantageError:
    return VantageError(
        "An unknown error occurred",
        code="unknown_error",
        status_code=status_code,
        details={
            "status": status_code,
            "reason": "unexpected response format",
        },
    )


def _has_validation_fields(issue: dict[str, Any]) -> bool:
    return (
        all(isinstance(issue.get(key), str) for key in _VALIDATION_ERROR_FIELDS)
        and isinstance(issue.get("params"), dict)
        and ("message" not in issue or isinstance(issue["message"], str))
    )


def _as_object(value: object) -> dict[str, Any] | None:
    if isinstance(value, dict):
        return cast(dict[str, Any], value)

    return None


__all__ = [
    "VantageError",
    "AggregateError",
    "error_from_response",
]
