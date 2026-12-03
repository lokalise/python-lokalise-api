"""
lokalise.models.vantage.upload
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage file upload.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class UploadModel(VantageModel):
    """Represents a file upload in a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "upload_id",
        "batch_id",
        "file_name",
        "size",
        "created_at",
        "status",
        "word_count",
        "locale",
        "item_id",
        "error",
    )

    upload_id: str | None
    batch_id: str | None
    file_name: str | None
    size: int | None
    created_at: str | None
    status: str | None
    word_count: int | None
    locale: str | None
    item_id: str | None
    error: dict[str, str] | None
