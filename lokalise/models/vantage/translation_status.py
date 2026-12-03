"""
lokalise.models.vantage.translation_status
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage translation status.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class TranslationStatusModel(VantageModel):
    """Represents the translation status of a Vantage import."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "project_id",
        "import_id",
        "status",
        "languages",
    )

    project_id: str | None
    import_id: str | None
    status: str | None
    languages: list[dict[str, str]] | None
