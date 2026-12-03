from collections.abc import Sequence
from typing import Any

from .base import ClientError

class VantageError(ClientError):
    message: str
    code: str
    details: dict[str, Any] | None
    status_code: int | None
    validation_errors: list[dict[str, Any]] | None

    def __init__(
        self,
        message: str,
        *,
        code: str,
        details: dict[str, Any] | None = None,
        status_code: int | None = None,
    ) -> None: ...
    def detailed_message(self) -> str: ...

class AggregateError(VantageError):
    errors: tuple[VantageError, ...]

    def __init__(
        self,
        errors: Sequence[VantageError],
        *,
        status_code: int,
    ) -> None: ...

def error_from_response(
    body: object,
    *,
    status_code: int,
) -> VantageError: ...

__all__ = [
    "VantageError",
    "AggregateError",
    "error_from_response",
]
