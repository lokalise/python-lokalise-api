from typing import Any, ClassVar

from lokalise.collections.base_collection import BaseCollection, TModel
from lokalise.mixins.cursor_pagination import CursorPaginationMixin
from lokalise.models.resource_model import ResourceModel

class VantageCollection(CursorPaginationMixin, BaseCollection[TModel]):
    DATA_KEY: ClassVar[str]
    MODEL_KLASS: ClassVar[type[ResourceModel]]

    meta_count: int

    def __init__(self, raw_data: dict[str, Any]) -> None: ...
    @property
    def cursor(self) -> str | None: ...
