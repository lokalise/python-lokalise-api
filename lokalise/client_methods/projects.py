"""
lokalise.client_methods.projects
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
This module contains API client definition for projects.
"""

from typing import Any

from lokalise.collections.projects import ProjectsCollection
from lokalise.models.project import ProjectModel
from lokalise.response.expert import ApiResponse

from ..mixins.endpoint_provider import EndpointProviderMixin


class ProjectMethods(EndpointProviderMixin):
    """Project client methods."""

    def projects(self, params: dict[str, str | int] | None = None) -> ProjectsCollection:
        """Fetches all projects available to the currently authorized user
        (identified by the API token).

        :param dict params: (optional) Pagination params
        :return: Collection of projects
        """
        raw_projects = self.expert_endpoint("projects").all(params=params)
        return ProjectsCollection(raw_projects)

    def project(self, project_id: str) -> ProjectModel:
        """Fetches a single project by ID.

        :param str project_id: ID of the project to fetch
        :return: Project model
        """
        raw_project = self.expert_endpoint("projects").find(parent_id=project_id)
        return ProjectModel(raw_project)

    def create_project(self, params: dict[str, Any]) -> ProjectModel:
        """Creates a new project.

        :param dict params: Project parameters
        :return: Project model
        """
        raw_project = self.expert_endpoint("projects").create(params=params)
        return ProjectModel(raw_project)

    def update_project(self, project_id: str, params: dict[str, Any]) -> ProjectModel:
        """Updates a project.

        :param str project_id: ID of the project to update
        :param dict params: Project parameters
        :return: Project model
        """
        raw_project = self.expert_endpoint("projects").update(params=params, parent_id=project_id)
        return ProjectModel(raw_project)

    def empty_project(self, project_id: str) -> ApiResponse:
        """Empties a given project by removing all keys and translations.

        :param str project_id: ID of the project to empty
        :return: Dictionary with the project ID and "keys_deleted" set to True
        """
        return self.expert_endpoint("projects").empty(parent_id=project_id)

    def delete_project(self, project_id: str) -> ApiResponse:
        """Deletes a given project.

        :param str project_id: ID of the project to delete
        :return: Dictionary with project ID and "project_deleted" set to True
        """
        return self.expert_endpoint("projects").delete(parent_id=project_id)
