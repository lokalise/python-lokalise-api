from lokalise.models.vantage.base_model import VantageModel

class TranslationStatusModel(VantageModel):
    project_id: str | None
    import_id: str | None
    status: str | None
    languages: list[dict[str, str]] | None
