"""
lokalise.client_methods.vantage.exports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for exports.
"""

from typing import Any

from lokalise.collections.vantage.exports import ExportsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.export import ExportModel
from lokalise.models.vantage.export_download_url import ExportDownloadUrlModel


class ExportMethods(EndpointProviderMixin):
    """Vantage export client methods."""

    def exports(
        self,
        project_id: str,
        params: dict[str, Any] | None = None,
    ) -> ExportsCollection:
        """List exports belonging to a project."""
        response = self.vantage_endpoint("exports").all(
            params=params,
            project_id=project_id,
        )

        return ExportsCollection(response)

    def export(
        self,
        project_id: str,
        export_id: str,
    ) -> ExportModel:
        """Fetch a single export."""
        response = self.vantage_endpoint("exports").find(
            project_id=project_id,
            export_id=export_id,
        )

        return ExportModel.from_response(response)

    def create_export(
        self,
        project_id: str,
        params: dict[str, Any] | None = None,
    ) -> ExportModel:
        """Start a project export."""
        response = self.vantage_endpoint("exports").create(
            params={} if params is None else params,
            project_id=project_id,
        )

        return ExportModel.from_response(response)

    def export_download_url(
        self,
        project_id: str,
        export_id: str,
    ) -> ExportDownloadUrlModel:
        """Fetch a download URL for a completed export."""
        response = self.vantage_endpoint("exports").download_url(
            project_id=project_id,
            export_id=export_id,
        )

        return ExportDownloadUrlModel.from_response(response)
