"""
lokalise.models.vantage.upload_batch
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a batch of staged Vantage uploads.
"""

from typing import Any, ClassVar

from lokalise.models.vantage.base_model import VantageModel


class UploadBatchModel(VantageModel):
    """Represents a batch of staged Vantage uploads."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "batch_id",
        "uploads",
    )

    batch_id: str | None
    uploads: list[dict[str, Any]] | None
