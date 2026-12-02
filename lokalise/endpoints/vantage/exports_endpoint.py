"""
lokalise.endpoints.vantage.exports_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage exports endpoint.
"""

from typing import ClassVar

import lokalise.request as request
from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint
from lokalise.response.vantage import VantageResponse


class ExportsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage exports endpoint."""

    PATH = "projects/$project_id/exports"
    FIND_PATH = "projects/$project_id/exports/$export_id"

    DOWNLOAD_URL_PATH: ClassVar[str] = (
        "projects/$project_id/exports/$export_id/download-url"
    )

    def download_url(
        self,
        project_id: str,
        export_id: str,
    ) -> VantageResponse:
        """Fetch a download URL for a completed export."""
        path = self._path_with_params(
            self.DOWNLOAD_URL_PATH,
            project_id=project_id,
            export_id=export_id,
        )

        return self._build_response(request.get(self.client, path))