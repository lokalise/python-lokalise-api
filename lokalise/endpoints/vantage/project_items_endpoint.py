"""
lokalise.endpoints.vantage.project_items_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage project items endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class ProjectItemsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage project items endpoint."""

    PATH = "projects/$project_id/items"
