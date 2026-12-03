"""
lokalise.collections.vantage.uploads
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage uploads.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.upload import UploadModel


class UploadsCollection(VantageCollection[UploadModel]):
    """Paginated collection of Vantage uploads."""

    MODEL_KLASS = UploadModel
