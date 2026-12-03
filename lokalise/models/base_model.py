"""
lokalise.models.base_model
~~~~~~~~~~~~~~~~~~~~~~~~~

Base model for Lokalise Expert API resources.
"""

from typing import Any, ClassVar, cast

from .resource_model import ResourceModel


class BaseModel(ResourceModel):
    """Base class for Expert API resource models."""

    COMMON_ATTRS: ClassVar[tuple[str, ...]] = (
        "project_id",
        "user_id",
        "branch",
        "team_id",
    )

    DATA_KEY: ClassVar[str] = ""

    project_id: str | None = None
    user_id: int | None = None
    branch: str | None = None
    team_id: int | None = None

    def __init__(self, raw_data: dict[str, Any]) -> None:
        """Create a model from an Expert API response."""
        super().__init__(raw_data)

        self.__extract_common_attrs(raw_data)

        nested_data = raw_data.get(self.DATA_KEY)

        if isinstance(nested_data, dict):
            data = cast(dict[str, Any], nested_data)
        else:
            data = raw_data

        for attr in self.ATTRS:
            setattr(self, attr, data.get(attr))

    def __extract_common_attrs(
        self,
        raw_data: dict[str, Any],
    ) -> None:
        """Extract common attributes from the response."""
        for attr in self.COMMON_ATTRS:
            if attr not in self.ATTRS and attr in raw_data:
                setattr(self, attr, raw_data[attr])
