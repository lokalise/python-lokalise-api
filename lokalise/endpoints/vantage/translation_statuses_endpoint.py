"""
lokalise.endpoints.vantage.translation_statuses_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage translation statuses endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class TranslationStatusesEndpoint(BaseVantageEndpoint):
    """Describes the Vantage translation statuses endpoint."""

    PATH = "projects/$project_id/translation-statuses/$import_id"
