"""
lokalise.client_methods.vantage.tasks
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for tasks.
"""

from typing import Any

from lokalise.collections.vantage.tasks import TasksCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin


class TaskMethods(EndpointProviderMixin):
    """Vantage task client methods."""

    def tasks(
        self,
        team_id: str,
        project_id: str,
        params: dict[str, Any] | None = None,
    ) -> TasksCollection:
        """List tasks belonging to a project."""
        response = self.vantage_endpoint("tasks").all(
            params=params,
            team_id=team_id,
            project_id=project_id,
        )

        return TasksCollection(response)
