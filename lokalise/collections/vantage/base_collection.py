"""
lokalise.collections.vantage_collection
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Base collection for Lokalise Vantage API resources.
"""

from typing import Any, ClassVar, cast

from lokalise.collections.base_collection import BaseCollection, TModel
from lokalise.mixins.cursor_pagination import CursorPaginationMixin
from lokalise.models.resource_model import ResourceModel
from lokalise.models.vantage.base_model import VantageModel


class VantageCollection(CursorPaginationMixin, BaseCollection[TModel]):
    """Base collection for Vantage API cursor-paginated responses."""

    DATA_KEY: ClassVar[str] = "data"
    MODEL_KLASS: ClassVar[type[ResourceModel]] = VantageModel

    meta_count: int

    def __init__(self, raw_data: dict[str, Any]) -> None:
        if self.DATA_KEY not in raw_data:
            raise ValueError(f"Missing Vantage collection field: {self.DATA_KEY}")

        super().__init__(raw_data)
        self._load_pagination(raw_data)

    @property
    def cursor(self) -> str | None:
        """Return the cursor from Vantage pagination metadata."""
        return self.next_cursor

    def _load_pagination(self, raw_data: dict[str, Any]) -> None:
        """Extract and validate Vantage pagination metadata."""
        raw_meta: object = raw_data.get("meta")

        if not isinstance(raw_meta, dict):
            raise ValueError("Vantage pagination metadata is missing")

        meta = cast(dict[str, object], raw_meta)

        try:
            count = meta["count"]
            has_more = meta["hasMore"]
        except KeyError as exc:
            raise ValueError(f"Missing Vantage pagination field: {exc.args[0]}") from exc

        if not isinstance(count, int) or isinstance(count, bool):
            raise TypeError("Expected 'meta.count' to be an integer")

        if count < 0:
            raise ValueError("'meta.count' must be non-negative")

        self._set_cursor_pagination(
            has_more=has_more,
            next_cursor=meta.get("cursor"),
        )

        self.meta_count = count
