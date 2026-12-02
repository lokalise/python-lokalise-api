"""
lokalise.models.resource_model
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Common base class for API resource models.
"""

from typing import Any, ClassVar


class ResourceModel:
    """Base representation of an API resource."""

    ATTRS: ClassVar[tuple[str, ...]] = ()

    raw_data: dict[str, Any]

    def __init__(self, raw_data: dict[str, Any]) -> None:
        self.raw_data = raw_data

    def __str__(self) -> str:
        """Return a string representation of the model."""
        return "\n".join(f"{attr}: {getattr(self, attr)}" for attr in self.ATTRS)
