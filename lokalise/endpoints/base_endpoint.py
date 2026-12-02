"""
lokalise.endpoints.base_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Endpoint parent classes inherited by specific endpoints.
"""

from abc import ABC, abstractmethod
from string import Template
from typing import TYPE_CHECKING, Any, ClassVar, Generic, Literal, TypeVar

from requests import Response

from lokalise.response.base import BaseResponse
from lokalise.response.expert import ApiResponse

from .. import request
from ..types import JsonBody

if TYPE_CHECKING:
    from ..base_client import BaseClient


ResponseT = TypeVar(
    "ResponseT",
    bound=BaseResponse,
    covariant=True,
)


class Endpoint(Generic[ResponseT], ABC):
    """Common base class for Lokalise API endpoints.

    :attribute PATH: Template of the relative API endpoint path,
        for example:

        projects
        projects/system_languages
        projects/$parent_id/contributors
        projects/$parent_id/keys/$resource_id/comments/$subresource_id

    The actual path is generated using the provided IDs.
    """

    PATH: str = ""
    FIND_PATH: ClassVar[str | None] = None
    UPDATE_PATH: ClassVar[str | None] = None
    UPDATE_METHOD: ClassVar[Literal["PUT", "PATCH"]] = "PUT"

    def __init__(self, client: "BaseClient") -> None:
        """Create a new endpoint."""
        self.client = client

    @staticmethod
    @abstractmethod
    def _build_response(response: Response) -> ResponseT:
        """Build an API-specific response."""

    def all(
        self,
        params: dict[str, Any] | None = None,
        **ids: str | int | None,
    ) -> ResponseT:
        path = self.path_with_params(**ids)
        return self._build_response(request.get(self.client, path, params))

    def find(
        self,
        params: dict[str, Any] | None = None,
        **ids: str | int | None,
    ) -> ResponseT:
        if self.FIND_PATH is None:
            path = self.path_with_params(**ids)
        else:
            path = self._path_with_params(self.FIND_PATH, **ids)

        return self._build_response(request.get(self.client, path, params))

    def create(
        self,
        params: JsonBody | None = None,
        wrapper_attr: str | None = None,
        **ids: str | int | None,
    ) -> ResponseT:
        if wrapper_attr and params is not None:
            params = {wrapper_attr: params if isinstance(params, list) else [params]}

        path = self.path_with_params(**ids)
        return self._build_response(request.post(self.client, path, params))

    def update(
        self,
        params: JsonBody | None = None,
        wrapper_attr: str | None = None,
        **ids: str | int | None,
    ) -> ResponseT:
        if wrapper_attr and params is not None:
            params = {wrapper_attr: params if isinstance(params, list) else [params]}

        if self.UPDATE_PATH is None:
            path = self.path_with_params(**ids)
        else:
            path = self._path_with_params(self.UPDATE_PATH, **ids)

        if self.UPDATE_METHOD == "PATCH":
            response = request.patch(self.client, path, params)
        else:
            response = request.put(self.client, path, params)

        return self._build_response(response)

    def delete(
        self,
        params: JsonBody | None = None,
        wrapper_attr: str | None = None,
        **ids: str | int | None,
    ) -> ResponseT:
        if wrapper_attr:
            params = {wrapper_attr: params}

        path = self.path_with_params(**ids)
        return self._build_response(request.delete(self.client, path, params))

    def path_with_params(self, **ids: str | int | None) -> str:
        """Generate a relative endpoint path using the provided IDs."""
        return self._path_with_params(self.PATH, **ids)

    def _path_with_params(
        self,
        template: str,
        /,
        **ids: str | int | None,
    ) -> str:
        """Substitute IDs into the given path template."""
        values: dict[str, str | int] = {
            "parent_id": "",
            "resource_id": "",
            "subresource_id": "",
        }

        values.update({key: value for key, value in ids.items() if value is not None})

        try:
            return Template(template).substitute(values)
        except KeyError as exc:
            raise ValueError(f"Missing required path parameter: {exc}") from None


class BaseEndpoint(Endpoint[ApiResponse]):
    """Base class for Expert API endpoints."""

    @staticmethod
    def _build_response(response: Response) -> ApiResponse:
        return ApiResponse(response)
