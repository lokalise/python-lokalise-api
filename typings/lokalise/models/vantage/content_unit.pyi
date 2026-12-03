from lokalise.models.vantage.base_model import VantageModel

class ContentUnitModel(VantageModel):
    id: str | None
    project_id: str | None
    type: str | None
    key: str | None
    position: int | None
    source_segments_count: int | None
