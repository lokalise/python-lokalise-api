"""
Tests for the JWT endpoint.
"""

from unittest.mock import Mock, patch

import pytest
from lokalise.client import Client
from lokalise.models.jwt import JwtModel
from requests import Response

PROJECT_ID = "2273827860c1e2473eb195.11207948"


@pytest.mark.vcr
def test_jwt(client: Client) -> None:
    """Tests fetching of JWT"""
    resp = client.jwt(PROJECT_ID)
    assert "eyJ0eXAiOiJKV1" in resp.jwt


def test_jwt_with_params(client: Client) -> None:
    params = {"service": "ota"}

    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {"jwt": "test-jwt"}

    with patch(
        "lokalise.endpoints.base_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        result = client.jwt(PROJECT_ID, params=params)

    assert isinstance(result, JwtModel)
    assert result.jwt == "test-jwt"

    mock_post.assert_called_once_with(
        client,
        f"projects/{PROJECT_ID}/tokens",
        params,
    )
