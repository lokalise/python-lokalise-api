"""
lokalise.collections.vantage.content_units
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage content units.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.content_unit import ContentUnitModel


class ContentUnitsCollection(VantageCollection[ContentUnitModel]):
    """Collection of Vantage content units."""

    MODEL_KLASS = ContentUnitModel
