from collections.abc import Sequence
from typing import Any, TypeVar

from lokalise.models.resource_model import ResourceModel

TVantageModel = TypeVar("TVantageModel", bound="VantageModel")

class VantageModel(ResourceModel):
    warnings: list[object]

    def __init__(
        self,
        raw_data: dict[str, Any],
        *,
        warnings: Sequence[object] | None = None,
    ) -> None: ...
    @classmethod
    def from_response(
        cls: type[TVantageModel],
        response: dict[str, Any],
    ) -> TVantageModel: ...
