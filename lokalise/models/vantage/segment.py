"""
lokalise.models.vantage.segment
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage segment.
"""

from typing import Any, ClassVar

from lokalise.models.vantage.base_model import VantageModel


class SegmentModel(VantageModel):
    """Represents a segment belonging to a Vantage content unit."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "id",
        "number",
        "value",
        "status",
        "last_change_source",
        "content_language_id",
        "content_unit_id",
        "project_id",
        "metadata",
        "created_at",
        "updated_at",
    )

    id: str | None
    number: int | None
    value: str | None
    status: str | None
    last_change_source: str | None
    content_language_id: str | None
    content_unit_id: str | None
    project_id: str | None
    metadata: dict[str, Any] | None
    created_at: str | None
    updated_at: str | None
