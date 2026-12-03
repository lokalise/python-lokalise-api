"""
Tests for the endpoint provider mixin.
"""

from unittest.mock import patch

import pytest
from lokalise import Client, ClientV1, ClientVantage
from lokalise.endpoints.base_endpoint import BaseEndpoint
from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


def test_rejects_invalid_expert_endpoint(client: Client) -> None:
    endpoint = BaseVantageEndpoint(client)

    with patch.object(
        client,
        "get_endpoint",
        return_value=endpoint,
    ) as mock_get_endpoint:
        with pytest.raises(
            TypeError,
            match="Invalid Expert endpoint: projects",
        ):
            client.expert_endpoint("projects")

    mock_get_endpoint.assert_called_once_with("projects")


def test_rejects_invalid_vantage_endpoint(
    client_vantage: ClientVantage,
) -> None:
    endpoint = BaseEndpoint(client_vantage)

    with patch.object(
        client_vantage,
        "get_endpoint",
        return_value=endpoint,
    ) as mock_get_endpoint:
        with pytest.raises(
            TypeError,
            match="Invalid Vantage endpoint: projects",
        ):
            client_vantage.vantage_endpoint("projects")

    mock_get_endpoint.assert_called_once_with(
        "projects",
        namespace="vantage",
    )


def test_rejects_invalid_v1_endpoint(clientv1: ClientV1) -> None:
    endpoint = BaseVantageEndpoint(clientv1)

    with patch.object(
        clientv1,
        "get_endpoint",
        return_value=endpoint,
    ) as mock_get_endpoint:
        with pytest.raises(
            TypeError,
            match="Invalid v1 endpoint: projects",
        ):
            clientv1.v1_endpoint("projects")

    mock_get_endpoint.assert_called_once_with(
        "projects",
        namespace="v1",
    )
