"""
lokalise.collections.vantage.project_items
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage project items.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.project_item import ProjectItemModel


class ProjectItemsCollection(VantageCollection[ProjectItemModel]):
    """Paginated collection of Vantage project items."""

    MODEL_KLASS = ProjectItemModel
