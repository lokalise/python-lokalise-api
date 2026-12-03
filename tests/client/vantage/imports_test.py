"""
Tests for Vantage API import client methods.
"""

from typing import Any
from unittest.mock import Mock, patch

import pytest
from lokalise import ClientVantage
from lokalise.models.vantage.import_model import ImportModel
from requests import Response

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
BATCH_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
IMPORT_ID = "019d29da-4444-7444-8444-444444444444"
UPLOAD_ID = "019d29da-1111-7111-8111-111111111111"
SECOND_UPLOAD_ID = "019d29da-2222-7222-8222-222222222222"

IMPORT_PATH = f"projects/{PROJECT_ID}/imports"


@pytest.mark.parametrize(
    "params",
    [
        {
            "batchId": BATCH_ID,
        },
        {
            "uploads": [
                {"uploadId": UPLOAD_ID},
                {"uploadId": SECOND_UPLOAD_ID},
            ],
        },
    ],
    ids=["by_batch_id", "by_upload_ids"],
)
def test_create_import(
    client_vantage: ClientVantage,
    params: dict[str, Any],
) -> None:
    response = Mock(spec=Response)
    response.status_code = 202
    response.headers = {}
    response.json.return_value = {
        "data": {
            "importId": IMPORT_ID,
        },
    }

    with patch(
        "lokalise.endpoints.base_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        result = client_vantage.create_import(PROJECT_ID, params)

    assert isinstance(result, ImportModel)
    assert result.import_id == IMPORT_ID
    assert result.raw_data == {"importId": IMPORT_ID}
    assert result.warnings == []

    mock_post.assert_called_once_with(
        client_vantage,
        IMPORT_PATH,
        params,
    )
