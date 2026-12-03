"""
lokalise.endpoints.vantage.projects_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage projects endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class ProjectsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage projects endpoint."""

    PATH = "teams/$team_id/projects"
    FIND_PATH = "projects/$project_id"
