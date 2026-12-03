from typing import Any

from lokalise.models.vantage.base_model import VantageModel

class SegmentModel(VantageModel):
    id: str | None
    number: int | None
    value: str | None
    status: str | None
    last_change_source: str | None
    content_language_id: str | None
    content_unit_id: str | None
    project_id: str | None
    metadata: dict[str, Any] | None
    created_at: str | None
    updated_at: str | None
