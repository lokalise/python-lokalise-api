from collections.abc import Mapping
from typing import Any, NoReturn

from requests import Response

from .base import BaseResponse

class ApiResponse(BaseResponse):
    @staticmethod
    def _check_error(response: Response, data: object) -> None: ...
    @property
    def response_too_big(self) -> bool: ...

def raise_on_error(
    response: Response,
    data: Mapping[str, Any] | None,
) -> None: ...
def respond_with_error(
    data: Mapping[str, Any] | None,
    status_code: int,
    *,
    headers: Mapping[str, str] | None = None,
    message_hint: str | None = None,
) -> NoReturn: ...
