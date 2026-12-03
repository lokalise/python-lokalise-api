from typing import Any

from lokalise.models.vantage.base_model import VantageModel

class UploadBatchModel(VantageModel):
    batch_id: str | None
    uploads: list[dict[str, Any]] | None
