"""
lokalise.client_methods.vantage.imports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for imports.
"""

from typing import Any

from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.import_model import ImportModel


class ImportMethods(EndpointProviderMixin):
    """Vantage import client methods."""

    def create_import(
        self,
        project_id: str,
        params: dict[str, Any],
    ) -> ImportModel:
        """Import previously uploaded files into a project."""
        response = self.vantage_endpoint("imports").create(
            params=params,
            project_id=project_id,
        )

        return ImportModel.from_response(response)
