"""
lokalise.endpoints.vantage.project_languages_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage project languages endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class ProjectLanguagesEndpoint(BaseVantageEndpoint):
    """Describes the Vantage project languages endpoint."""

    PATH = "projects/$project_id/languages"
