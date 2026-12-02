"""
lokalise.client_methods.vantage.project_languages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for project languages.
"""

from lokalise.collections.vantage.project_languages import (
    ProjectLanguagesCollection,
)
from lokalise.mixins.endpoint_provider import EndpointProviderMixin


class ProjectLanguageMethods(EndpointProviderMixin):
    """Vantage project language client methods."""

    def project_languages(
        self,
        project_id: str,
    ) -> ProjectLanguagesCollection:
        """List languages configured for a project."""
        response = self.vantage_endpoint("project_languages").all(
            project_id=project_id,
        )

        return ProjectLanguagesCollection(response)
