"""
lokalise.endpoints.vantage.uploads_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage uploads endpoint.
"""

from typing import Any, ClassVar

import lokalise.request as request
from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint
from lokalise.response.vantage import VantageResponse


class UploadsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage uploads endpoint."""

    PATH = "projects/$project_id/uploads"

    COMPLETE_PATH: ClassVar[str] = "projects/$project_id/uploads/actions/complete"

    def complete(
        self,
        project_id: str,
        params: dict[str, Any],
    ) -> VantageResponse:
        """Mark staged uploads as complete."""
        path = self._path_with_params(
            self.COMPLETE_PATH,
            project_id=project_id,
        )

        return self._build_response(request.post(self.client, path, params))
