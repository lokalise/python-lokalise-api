"""
lokalise.collections.vantage.segments
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage segments.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.segment import SegmentModel


class SegmentsCollection(VantageCollection[SegmentModel]):
    """Paginated collection of Vantage segments."""

    MODEL_KLASS = SegmentModel
