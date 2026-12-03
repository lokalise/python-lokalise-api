"""
lokalise.client_methods.vantage.translation_statuses
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for translation statuses.
"""

from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.translation_status import TranslationStatusModel


class TranslationStatusMethods(EndpointProviderMixin):
    """Vantage translation status client methods."""

    def translation_status(
        self,
        project_id: str,
        import_id: str,
    ) -> TranslationStatusModel:
        """Fetch the translation status of an import."""
        response = self.vantage_endpoint("translation_statuses").find(
            project_id=project_id,
            import_id=import_id,
        )

        return TranslationStatusModel.from_response(response)
