"""
lokalise.endpoints.vantage.imports_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage imports endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class ImportsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage imports endpoint."""

    PATH = "projects/$project_id/imports"
