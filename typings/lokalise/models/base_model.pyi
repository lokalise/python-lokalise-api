from typing import Any, ClassVar

from lokalise.models.resource_model import ResourceModel

class BaseModel(ResourceModel):
    COMMON_ATTRS: ClassVar[tuple[str, ...]]
    DATA_KEY: ClassVar[str]

    project_id: str | None
    user_id: int | None
    branch: str | None
    team_id: int | None

    def __init__(self, raw_data: dict[str, Any]) -> None: ...
