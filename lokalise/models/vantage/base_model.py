"""
lokalise.models.vantage_model
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Base model for Lokalise Vantage API resources.
"""

from collections.abc import Sequence
from typing import Any, TypeVar, cast

from ..resource_model import ResourceModel

TVantageModel = TypeVar(
    "TVantageModel",
    bound="VantageModel",
)


class VantageModel(ResourceModel):
    """Base class for Vantage API resource models."""

    warnings: list[object]

    def __init__(
        self,
        raw_data: dict[str, Any],
        *,
        warnings: Sequence[object] | None = None,
    ) -> None:
        """Create a model from individual resource data."""
        super().__init__(raw_data)

        self.warnings = list(warnings) if warnings is not None else []

        for attr in self.ATTRS:
            json_key = _snake_to_lower_camel(attr)
            setattr(self, attr, raw_data.get(json_key))

    @classmethod
    def from_response(
        cls: type[TVantageModel],
        response: dict[str, Any],
    ) -> TVantageModel:
        """Create a model from a complete Vantage API response."""
        if "data" not in response:
            raise ValueError("Vantage response data is missing")

        raw_data: object = response["data"]
        raw_warnings: object = response.get("warnings", [])

        if not isinstance(raw_data, dict):
            raise TypeError("Expected 'data' to be a dictionary")

        if not isinstance(raw_warnings, list):
            raise TypeError("Expected 'warnings' to be a list")

        return cls(
            cast(dict[str, Any], raw_data),
            warnings=cast(list[object], raw_warnings),
        )


def _snake_to_lower_camel(name: str) -> str:
    """Convert a snake_case attribute name to lower camelCase."""
    first, *remaining = name.split("_")

    return first + "".join(part[:1].upper() + part[1:] for part in remaining)
