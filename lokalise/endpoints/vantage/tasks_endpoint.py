"""
lokalise.endpoints.vantage.tasks_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage tasks endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class TasksEndpoint(BaseVantageEndpoint):
    """Describes the Vantage tasks endpoint."""

    PATH = "teams/$team_id/projects/$project_id/tasks"
