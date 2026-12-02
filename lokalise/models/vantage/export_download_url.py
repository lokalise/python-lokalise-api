"""
lokalise.models.vantage.export_download_url
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage export download URL.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ExportDownloadUrlModel(VantageModel):
    """Represents a download URL for a completed Vantage export."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "download_url",
    )

    download_url: str | None