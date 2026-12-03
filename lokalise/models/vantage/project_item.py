"""
lokalise.models.vantage.project_item
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage project item.
"""

from typing import ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ProjectItemModel(VantageModel):
    """Represents an item belonging to a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "id",
        "project_id",
        "name",
        "created_at",
        "updated_at",
    )

    id: str | None
    project_id: str | None
    name: str | None
    created_at: str | None
    updated_at: str | None
