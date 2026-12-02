from lokalise.models.vantage.base_model import VantageModel

class ProjectLanguageModel(VantageModel):
    language_id: str | None
    locale: str | None
    language_name: str | None
    is_rtl: bool | None
