from typing import Any, ClassVar

class ResourceModel:
    ATTRS: ClassVar[tuple[str, ...]]

    raw_data: dict[str, Any]

    def __init__(self, raw_data: dict[str, Any]) -> None: ...
    def __str__(self) -> str: ...
