"""
lokalise.endpoints.vantage.content_units_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage content units endpoint.
"""

from .base_endpoint import BaseVantageEndpoint


class ContentUnitsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage content units endpoint."""

    PATH = "projects/$project_id/items/$item_id/content-units"
