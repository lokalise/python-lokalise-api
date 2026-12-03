"""
lokalise.collections.vantage.projects
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage projects.
"""

from lokalise.collections.vantage.base_collection import VantageCollection
from lokalise.models.vantage.project import ProjectModel


class ProjectsCollection(VantageCollection[ProjectModel]):
    """Paginated collection of Vantage projects."""

    MODEL_KLASS = ProjectModel
