"""
lokalise.models.vantage.content_unit
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage content unit.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ContentUnitModel(VantageModel):
    """Represents a content unit in a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "id",
        "project_id",
        "type",
        "key",
        "position",
        "source_segments_count",
    )

    id: str | None
    project_id: str | None
    type: str | None
    key: str | None
    position: int | None
    source_segments_count: int | None
