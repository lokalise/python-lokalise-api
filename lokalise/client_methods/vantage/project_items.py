"""
lokalise.client_methods.vantage.project_items
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for project items.
"""

from typing import Any

from lokalise.collections.vantage.project_items import ProjectItemsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin


class ProjectItemMethods(EndpointProviderMixin):
    """Vantage project item client methods."""

    def project_items(
        self,
        project_id: str,
        params: dict[str, Any] | None = None,
    ) -> ProjectItemsCollection:
        """List items belonging to a project."""
        response = self.vantage_endpoint("project_items").all(
            params=params,
            project_id=project_id,
        )

        return ProjectItemsCollection(response)
