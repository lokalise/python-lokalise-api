from lokalise.models.vantage.base_model import VantageModel


class ExportModel(VantageModel):
    export_id: str | None
    status: str | None
    created_at: str | None
    total_items_count: int | None
    processed_items_count: int | None
    fail_reason: str | None