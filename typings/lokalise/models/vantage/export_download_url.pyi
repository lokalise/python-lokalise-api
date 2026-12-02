from lokalise.models.vantage.base_model import VantageModel


class ExportDownloadUrlModel(VantageModel):
    download_url: str | None