"""
lokalise.models.vantage.import_model
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage project import.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ImportModel(VantageModel):
    """Represents a Vantage project import."""

    ATTRS: ClassVar[tuple[str, ...]] = ("import_id",)

    import_id: str | None
