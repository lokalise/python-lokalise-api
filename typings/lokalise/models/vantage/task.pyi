from typing import Any

from lokalise.models.vantage.base_model import VantageModel

class TaskModel(VantageModel):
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
