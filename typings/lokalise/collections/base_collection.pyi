from collections.abc import Iterator, Sequence
from typing import Any, ClassVar, TypeVar, overload

from lokalise.models.resource_model import ResourceModel

TModel = TypeVar("TModel", bound=ResourceModel)

class BaseCollection(Sequence[TModel]):
    DATA_KEY: ClassVar[str]
    COMMON_ATTRS: ClassVar[tuple[str, ...]]
    MODEL_KLASS: ClassVar[type[ResourceModel]]

    items: list[TModel]

    def __init__(self, raw_data: dict[str, Any]) -> None: ...
    def __iter__(self) -> Iterator[TModel]: ...
    def __len__(self) -> int: ...
    @overload
    def __getitem__(self, index: int) -> TModel: ...
    @overload
    def __getitem__(self, index: slice) -> list[TModel]: ...
