from lokalise.models.vantage.base_model import VantageModel

class ProjectItemModel(VantageModel):
    id: str | None
    project_id: str | None
    name: str | None
    created_at: str | None
    updated_at: str | None
