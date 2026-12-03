"""
Tests for the Lokalise Expert API v1 client.
"""

from lokalise.base_client import BaseClient
from lokalise.client_v1 import BASE_URL_V1, ClientV1


def test_client_v1_defaults() -> None:
    client = ClientV1("test-token")

    assert isinstance(client, BaseClient)
    assert client.token == "test-token"
    assert client.api_host == BASE_URL_V1
    assert client.api_host == "https://api.lokalise.com/v1/"
    assert client.connect_timeout is None
    assert client.read_timeout is None
    assert client.enable_compression is False


def test_client_v1_custom_api_host() -> None:
    client = ClientV1(
        "test-token",
        api_host="https://example.com/v1/",
    )

    assert client.api_host == "https://example.com/v1/"


def test_client_v1_custom_options() -> None:
    client = ClientV1(
        "test-token",
        connect_timeout=5,
        read_timeout=10,
        enable_compression=True,
    )

    assert client.token == "test-token"
    assert client.connect_timeout == 5
    assert client.read_timeout == 10
    assert client.enable_compression is True
    assert client.api_host == BASE_URL_V1
