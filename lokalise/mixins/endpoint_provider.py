from __future__ import annotations

from typing import TYPE_CHECKING, Literal, Protocol, overload

from lokalise.endpoints.base_endpoint import BaseEndpoint, Endpoint
from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint
from lokalise.response.base import BaseResponse

if TYPE_CHECKING:
    from lokalise.endpoints.branches_endpoint import BranchesEndpoint
    from lokalise.endpoints.files_endpoint import FilesEndpoint
    from lokalise.endpoints.projects_endpoint import ProjectsEndpoint
    from lokalise.endpoints.team_user_groups_endpoint import TeamUserGroupsEndpoint
    from lokalise.endpoints.translation_statuses_endpoint import TranslationStatusesEndpoint
    from lokalise.endpoints.vantage.exports_endpoint import ExportsEndpoint
    from lokalise.endpoints.vantage.uploads_endpoint import UploadsEndpoint
    from lokalise.endpoints.webhooks_endpoint import WebhooksEndpoint


class EndpointProviderMixin(Protocol):
    """Protocol for classes that provide endpoint loading."""

    def get_endpoint(
        self,
        name: str,
        namespace: str | None = None,
    ) -> Endpoint[BaseResponse]: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["branches"],
    ) -> BranchesEndpoint: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["files"],
    ) -> FilesEndpoint: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["webhooks"],
    ) -> WebhooksEndpoint: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["translation_statuses"],
    ) -> TranslationStatusesEndpoint: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["team_user_groups"],
    ) -> TeamUserGroupsEndpoint: ...

    @overload
    def expert_endpoint(
        self,
        name: Literal["projects"],
    ) -> ProjectsEndpoint: ...

    @overload
    def expert_endpoint(self, name: str) -> BaseEndpoint: ...

    def expert_endpoint(self, name: str) -> BaseEndpoint:
        """Load an Expert API endpoint with specialized typing."""
        endpoint = self.get_endpoint(name)

        if not isinstance(endpoint, BaseEndpoint):
            raise TypeError(f"Invalid Expert endpoint: {name}")

        return endpoint

    @overload
    def vantage_endpoint(self, name: Literal["exports"]) -> ExportsEndpoint: ...

    @overload
    def vantage_endpoint(
        self,
        name: Literal["uploads"],
    ) -> UploadsEndpoint: ...

    @overload
    def vantage_endpoint(self, name: str) -> BaseVantageEndpoint: ...

    def vantage_endpoint(self, name: str) -> BaseVantageEndpoint:
        """Load a Vantage API endpoint with specialized typing."""
        endpoint = self.get_endpoint(name, namespace="vantage")

        if not isinstance(endpoint, BaseVantageEndpoint):
            raise TypeError(f"Invalid Vantage endpoint: {name}")

        return endpoint

    def v1_endpoint(self, name: str) -> BaseEndpoint:
        """Load a v1 API endpoint."""
        endpoint = self.get_endpoint(name, namespace="v1")

        if not isinstance(endpoint, BaseEndpoint):
            raise TypeError(f"Invalid v1 endpoint: {name}")

        return endpoint
