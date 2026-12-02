"""
lokalise.collections.vantage.tasks
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage tasks.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.task import TaskModel


class TasksCollection(VantageCollection[TaskModel]):
    """Paginated collection of Vantage tasks."""

    MODEL_KLASS = TaskModel
