from abc import ABC, abstractmethod
from typing import Any

from requests import Response
from requests.structures import CaseInsensitiveDict

class BaseResponse(dict[str, Any], ABC):
    status_code: int
    headers: CaseInsensitiveDict[str]

    def __init__(self, response: Response) -> None: ...
    @staticmethod
    @abstractmethod
    def _check_error(response: Response, data: object) -> None: ...
