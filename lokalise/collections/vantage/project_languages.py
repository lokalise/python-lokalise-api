"""
lokalise.collections.vantage.project_languages
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Collection of Vantage project languages.
"""

from lokalise.collections.base_collection import BaseCollection
from lokalise.models.vantage.project_language import ProjectLanguageModel


class ProjectLanguagesCollection(BaseCollection[ProjectLanguageModel]):
    """Collection of Vantage project languages."""

    DATA_KEY = "data"
    MODEL_KLASS = ProjectLanguageModel
