from typing import Any

from lokalise.models.vantage.base_model import VantageModel

class ProjectModel(VantageModel):
    project_id: str | None
    team_id: str | None
    name: str | None
    description: str | None
    base_language: dict[str, str] | None
    target_languages: list[dict[str, str]] | None
    translation_settings: dict[str, Any] | None
    content_source_type: str | None
    content_source_name: str | None
    project_type: str | None
