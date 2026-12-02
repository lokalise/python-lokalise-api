"""
lokalise.client_methods.vantage.content_units
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for content units.
"""

from typing import Any

from lokalise.collections.vantage.content_units import ContentUnitsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin


class ContentUnitMethods(EndpointProviderMixin):
    """Vantage content unit client methods."""

    def content_units(
        self,
        project_id: str,
        item_id: str,
        params: dict[str, Any] | None = None,
    ) -> ContentUnitsCollection:
        """List content units of an item.

        :param project_id: Project ID.
        :param item_id: Item ID.
        :param params: Optional filtering and pagination parameters.
        :return: Collection of content units.
        """
        response = self.vantage_endpoint("content_units").all(
            params=params,
            project_id=project_id,
            item_id=item_id,
        )

        return ContentUnitsCollection(response)
