"""
lokalise.client_methods.vantage.uploads
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for uploads.
"""

from typing import Any

from lokalise.collections.vantage.uploads import UploadsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.upload_batch import UploadBatchModel


class UploadMethods(EndpointProviderMixin):
    """Vantage upload client methods."""

    def uploads(
        self,
        project_id: str,
        params: dict[str, Any] | None = None,
    ) -> UploadsCollection:
        """List uploads belonging to a project."""
        response = self.vantage_endpoint("uploads").all(
            params=params,
            project_id=project_id,
        )

        return UploadsCollection(response)

    def stage_uploads(
        self,
        project_id: str,
        params: dict[str, Any],
    ) -> UploadBatchModel:
        """Register files for uploading."""
        response = self.vantage_endpoint("uploads").create(
            params=params,
            project_id=project_id,
        )

        return UploadBatchModel.from_response(response)

    def complete_uploads(
        self,
        project_id: str,
        params: dict[str, Any],
    ) -> None:
        """Mark staged uploads as complete."""
        self.vantage_endpoint("uploads").complete(
            project_id=project_id,
            params=params,
        )
