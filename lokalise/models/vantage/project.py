"""
lokalise.models.vantage.project
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Model representing a Vantage project.
"""

from typing import Any, ClassVar

from lokalise.models.vantage.base_model import VantageModel


class ProjectModel(VantageModel):
    """Represents a Vantage project."""

    ATTRS: ClassVar[tuple[str, ...]] = (
        "project_id",
        "team_id",
        "name",
        "description",
        "base_language",
        "target_languages",
        "translation_settings",
        "content_source_type",
        "content_source_name",
        "project_type",
    )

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
