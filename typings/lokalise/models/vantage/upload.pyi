from lokalise.models.vantage.base_model import VantageModel

class UploadModel(VantageModel):
    upload_id: str | None
    batch_id: str | None
    file_name: str | None
    size: int | None
    created_at: str | None
    status: str | None
    word_count: int | None
    locale: str | None
    item_id: str | None
    error: dict[str, str] | None
