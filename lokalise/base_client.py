"""
lokalise.base_client
~~~~~~~~~~~~~~~~~~~~
This module contains the base Lokalise API client definition.
"""

import importlib
from typing import cast

from lokalise.endpoints.base_endpoint import Endpoint
from lokalise.response.base import BaseResponse
from lokalise.utils import snake_to_camel

from .types import FullClientProto, Number


class BaseClient(FullClientProto):
    """Base client used to configure and send Lokalise API requests."""

    TOKEN_HEADER = "X-Api-Token"

    def __init__(
        self,
        token: str,
        connect_timeout: Number | None = None,
        read_timeout: Number | None = None,
        enable_compression: bool = False,
        api_host: str | None = None,
    ) -> None:
        """Create a new Lokalise API client instance.

        Args:
            token: Your Lokalise API token (non-empty string).
            connect_timeout: Optional connection timeout in seconds. ``None`` means
                wait indefinitely.
            read_timeout: Optional read timeout in seconds. ``None`` means
                wait indefinitely.
            enable_compression: Whether to enable gzip compression (default: False).
            api_host: Optional custom API host. Defaults to the official Lokalise API.
        """
        self._token: str | None = None
        self._connect_timeout: Number | None = None
        self._read_timeout: Number | None = None
        self._enable_compression = False
        self._api_host: str | None = None
        self._token_header = self.TOKEN_HEADER

        self.token = token
        self.connect_timeout = connect_timeout
        self.read_timeout = read_timeout
        self.enable_compression = enable_compression
        self.api_host = api_host

    # ---------------------------------------------------------------------
    # Properties
    # ---------------------------------------------------------------------

    @property
    def token(self) -> str | None:
        """Return the current API token, or None if not set."""
        return self._token

    @token.setter
    def token(self, value: str | None) -> None:
        if not value:
            raise ValueError("token must be a non-empty string")

        self._token = self._prepare_token(value)

    @property
    def connect_timeout(self) -> Number | None:
        """Connection timeout in seconds, or ``None`` for no limit."""
        return self._connect_timeout

    @connect_timeout.setter
    def connect_timeout(self, value: Number | None) -> None:
        if value is not None and value <= 0:
            raise ValueError("connect_timeout must be positive or None")
        self._connect_timeout = value

    @property
    def read_timeout(self) -> Number | None:
        """Read timeout in seconds, or ``None`` for no limit."""
        return self._read_timeout

    @read_timeout.setter
    def read_timeout(self, value: Number | None) -> None:
        if value is not None and value <= 0:
            raise ValueError("read_timeout must be positive or None")
        self._read_timeout = value

    @property
    def enable_compression(self) -> bool:
        """Whether gzip compression is enabled."""
        return self._enable_compression

    @enable_compression.setter
    def enable_compression(self, value: bool) -> None:
        self._enable_compression = value

    @property
    def api_host(self) -> str | None:
        """Custom API host, or ``None`` to use the default Lokalise API."""
        return self._api_host

    @api_host.setter
    def api_host(self, value: str | None) -> None:
        self._api_host = value.strip() if value and value.strip() else None

    @property
    def token_header(self) -> str:
        """HTTP header key used for the API token."""
        return self._token_header

    def _prepare_token(self, token: str) -> str:
        return token

    # === Endpoint helpers
    def get_endpoint(
        self,
        name: str,
        namespace: str | None = None,
    ) -> Endpoint[BaseResponse]:
        """Lazily load and cache an endpoint.

        Args:
            name: Endpoint name, such as ``projects`` or ``audit_logs``.
            namespace: Optional nested endpoint package, such as
                ``v1`` or ``vantage``.
        """
        endpoint_name = f"{name}_endpoint"
        attr_name = f"_{namespace}_{endpoint_name}" if namespace else f"_{endpoint_name}"

        cached = getattr(self, attr_name, None)

        if cached is not None:
            return cast(Endpoint[BaseResponse], cached)

        endpoint_class = self._load_endpoint_class(
            name,
            endpoint_name,
            namespace,
        )

        endpoint = endpoint_class(self)
        setattr(self, attr_name, endpoint)

        return endpoint

    def _load_endpoint_class(
        self,
        name: str,
        endpoint_name: str,
        namespace: str | None,
    ) -> type[Endpoint[BaseResponse]]:
        class_name = snake_to_camel(endpoint_name)

        module_parts = [".endpoints"]

        if namespace:
            module_parts.append(namespace)

        module_parts.append(endpoint_name)

        module_path = ".".join(module_parts)
        qualified_name = f"{namespace}.{name}" if namespace else name

        try:
            module = importlib.import_module(
                module_path,
                package="lokalise",
            )
        except ModuleNotFoundError as exc:
            expected_module = f"lokalise{module_path}"

            if exc.name != expected_module:
                raise

            raise ValueError(f"Unknown endpoint: {qualified_name}") from exc

        try:
            return cast(
                type[Endpoint[BaseResponse]],
                getattr(module, class_name),
            )
        except AttributeError as exc:
            raise ValueError(f"Unknown endpoint: {qualified_name}") from exc
