"""
lokalise.collections.vantage.exports
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage exports.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.export import ExportModel


class ExportsCollection(VantageCollection[ExportModel]):
    """Paginated collection of Vantage exports."""

    MODEL_KLASS = ExportModel
