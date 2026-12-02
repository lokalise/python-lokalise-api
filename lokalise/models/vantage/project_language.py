"""
lokalise.models.vantage.project_language
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage project language.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ProjectLanguageModel(VantageModel):
    """Represents a language configured for a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "language_id",
        "locale",
        "language_name",
        "is_rtl",
    )

    language_id: str | None
    locale: str | None
    language_name: str | None
    is_rtl: bool | None
