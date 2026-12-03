"""
lokalise.client_methods.vantage.projects
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for projects.
"""

from typing import Any

from lokalise.collections.vantage.projects import ProjectsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.project import ProjectModel


class ProjectMethods(EndpointProviderMixin):
    """Vantage project client methods."""

    def projects(
        self,
        team_id: str,
        params: dict[str, Any] | None = None,
    ) -> ProjectsCollection:
        """List projects belonging to a team."""
        response = self.vantage_endpoint("projects").all(
            params=params,
            team_id=team_id,
        )

        return ProjectsCollection(response)

    def project(self, project_id: str) -> ProjectModel:
        """Fetch a single project."""
        response = self.vantage_endpoint("projects").find(
            project_id=project_id,
        )

        return ProjectModel.from_response(response)
