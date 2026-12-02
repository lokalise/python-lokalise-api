from requests import Response

from .base import BaseResponse

class VantageResponse(BaseResponse):
    @staticmethod
    def _check_error(response: Response, data: object) -> None: ...
