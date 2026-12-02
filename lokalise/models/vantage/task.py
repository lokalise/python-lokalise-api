"""
lokalise.models.vantage.task
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage task.
"""

from typing import Any, ClassVar

from lokalise.models.vantage.base_model import VantageModel


class TaskModel(VantageModel):
    """Represents a task in a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "id",
        "public_id",
        "title",
        "type",
        "status",
        "description",
        "task_assignments",
        "due_date",
        "created_at",
        "requested_by",
    )

    id: str | None
    public_id: str | None
    title: str | None
    type: str | None
    status: str | None
    description: str | None
    task_assignments: list[dict[str, Any]] | None
    due_date: str | None
    created_at: str | None
    requested_by: str | None
