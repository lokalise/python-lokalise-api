"""
lokalise.models.vantage.export
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage export.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ExportModel(VantageModel):
    """Represents a Vantage export operation and its status."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "export_id",
        "status",
        "created_at",
        "total_items_count",
        "processed_items_count",
        "fail_reason",
    )

    export_id: str | None
    status: str | None
    created_at: str | None
    total_items_count: int | None
    processed_items_count: int | None
    fail_reason: str | None
