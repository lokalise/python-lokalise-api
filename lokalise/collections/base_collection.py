"""
lokalise.collections.base_collection
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
Collection parent class inherited by specific collections.
"""

from collections.abc import Iterator, Sequence
from typing import Any, ClassVar, Generic, TypeVar, cast, overload

from ..models.base_model import BaseModel
from ..models.resource_model import ResourceModel

TModel = TypeVar("TModel", bound=ResourceModel)


class BaseCollection(Sequence[TModel], Generic[TModel]):
    """Base class for API resource collections.

    :attribute DATA_KEY: Key used to retrieve resource items
        from the response body. For example, ``contributors``
        for an Expert API response or ``data`` for a Vantage
        API response.

    :attribute MODEL_KLASS: Model class used to represent
        individual collection items.

    :attribute COMMON_ATTRS: Additional top-level response
        attributes to expose on the collection.
    """

    DATA_KEY: ClassVar[str] = ""
    MODEL_KLASS: ClassVar[type[ResourceModel]] = BaseModel
    COMMON_ATTRS: ClassVar[tuple[str, ...]] = ()

    items: list[TModel]

    def __init__(self, raw_data: dict[str, Any]) -> None:
        """Create a collection from parsed API response data.

        Individual resources are converted into model instances
        and stored in the ``items`` attribute.

        :param raw_data: Data returned by the API.
        """
        self.__extract_common_attrs(raw_data)
        self.items = self.__build_items(raw_data)

    def __iter__(self) -> Iterator[TModel]:
        return iter(self.items)

    def __len__(self) -> int:
        return len(self.items)

    @overload
    def __getitem__(self, index: int) -> TModel: ...
    @overload
    def __getitem__(self, index: slice) -> list[TModel]: ...

    def __getitem__(self, index: int | slice) -> TModel | list[TModel]:
        return self.items[index]

    def __extract_common_attrs(self, raw_data: dict[str, Any]) -> None:
        """Fetches common data from the response and sets the
        corresponding attributes.
        """
        for attr in self.COMMON_ATTRS:
            if attr in raw_data:
                setattr(self, attr, raw_data[attr])

    def __build_items(self, raw_data: dict[str, Any]) -> list[TModel]:
        raw_items_any = raw_data.get(self.DATA_KEY, [])

        if not isinstance(raw_items_any, list):
            raise TypeError(
                f"Expected '{self.DATA_KEY}' to be a list, " f"got {type(raw_items_any).__name__}"
            )

        raw_items_objects = cast(list[object], raw_items_any)

        if not all(isinstance(item, dict) for item in raw_items_objects):
            raise TypeError(f"Expected '{self.DATA_KEY}' items to be dictionaries")

        raw_items = cast(list[dict[str, Any]], raw_items_objects)
        model_klass = cast(type[TModel], self.MODEL_KLASS)

        return [model_klass(item) for item in raw_items]
