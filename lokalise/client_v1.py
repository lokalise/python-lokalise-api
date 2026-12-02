"""
lokalise.client_v1
~~~~~~~~~~~~~~~~~~

This module contains the Lokalise Expert API v1 client definition.
"""

from .base_client import BaseClient
from .client_methods.v1.audit_logs import AuditLogsMethods
from .types import Number

BASE_URL_V1 = "https://api.lokalise.com/v1/"


class ClientV1(BaseClient, AuditLogsMethods):
    """Client used to send Lokalise Expert API v1 requests."""

    def __init__(
        self,
        token: str,
        connect_timeout: Number | None = None,
        read_timeout: Number | None = None,
        enable_compression: bool = False,
        api_host: str | None = None,
    ) -> None:
        """Create a new Lokalise Expert API v1 client instance.

        Args:
            token: Your Lokalise API token (non-empty string).
            connect_timeout: Optional connection timeout in seconds.
                ``None`` means wait indefinitely.
            read_timeout: Optional read timeout in seconds.
                ``None`` means wait indefinitely.
            enable_compression: Whether to enable gzip compression.
            api_host: Optional custom API host. Defaults to the
                official Lokalise Expert API v1.
        """
        super().__init__(
            token=token,
            connect_timeout=connect_timeout,
            read_timeout=read_timeout,
            enable_compression=enable_compression,
            api_host=api_host,
        )

        if self.api_host is None:
            self.api_host = BASE_URL_V1
