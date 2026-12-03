"""
Tests for Vantage API upload client methods.
"""

import hashlib
from typing import Any
from unittest.mock import Mock, patch

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.uploads import UploadsCollection
from lokalise.models.vantage.upload import UploadModel
from lokalise.models.vantage.upload_batch import UploadBatchModel
from requests import Response

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
BATCH_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"
UPLOAD_ID = "019d29da-1111-7111-8111-111111111111"
SECOND_UPLOAD_ID = "019d29da-2222-7222-8222-222222222222"

UPLOAD_PATH = f"projects/{PROJECT_ID}/uploads"
COMPLETE_PATH = f"{UPLOAD_PATH}/actions/complete"

CONTENT = b'{"hello":"world"}'


def _file_params(
    file_name: str,
    mime_type: str = "application/json",
) -> dict[str, Any]:
    return {
        "fileName": file_name,
        "mimeType": mime_type,
        "size": len(CONTENT),
        "checksum": hashlib.md5(
            CONTENT,
            usedforsecurity=False,
        ).hexdigest(),
    }


@pytest.mark.vcr
def test_uploads(client_vantage: ClientVantage) -> None:
    uploads = client_vantage.uploads(PROJECT_ID)

    assert isinstance(uploads, UploadsCollection)
    assert len(uploads) > 0
    assert uploads.meta_count == len(uploads)
    assert list(uploads) == uploads.items

    for upload in uploads:
        assert isinstance(upload, UploadModel)

        assert upload.upload_id is not None
        assert upload.batch_id is not None
        assert upload.file_name is not None
        assert upload.status is not None

        assert upload.upload_id == upload.raw_data["uploadId"]
        assert upload.batch_id == upload.raw_data["batchId"]
        assert upload.file_name == upload.raw_data["fileName"]
        assert upload.size == upload.raw_data["size"]
        assert upload.created_at == upload.raw_data["createdAt"]
        assert upload.status == upload.raw_data["status"]
        assert upload.word_count == upload.raw_data.get("wordCount")
        assert upload.locale == upload.raw_data.get("locale")
        assert upload.item_id == upload.raw_data.get("itemId")
        assert upload.error == upload.raw_data.get("error")

        assert upload.warnings == []


@pytest.mark.vcr
def test_uploads_pagination(client_vantage: ClientVantage) -> None:
    uploads = client_vantage.uploads(PROJECT_ID)

    batch_ids = [upload.batch_id for upload in uploads if upload.batch_id is not None]

    batch_id = next(
        (candidate for candidate in batch_ids if batch_ids.count(candidate) >= 2),
        None,
    )

    assert batch_id is not None, "Expected a batch with at least two uploads"

    first_page = client_vantage.uploads(
        PROJECT_ID,
        params={
            "limit": 1,
            "filter-batch-id": batch_id,
        },
    )

    assert isinstance(first_page, UploadsCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1
    assert first_page[0].batch_id == batch_id

    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.uploads(
        PROJECT_ID,
        params={
            "limit": 1,
            "after": cursor,
            "filter-batch-id": batch_id,
        },
    )

    assert isinstance(second_page, UploadsCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], UploadModel)
    assert second_page[0].batch_id == batch_id
    assert second_page[0].upload_id != first_page[0].upload_id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
        assert second_page.cursor != cursor
    else:
        assert not second_page.has_next_cursor()


def test_stage_uploads(client_vantage: ClientVantage) -> None:
    params = {
        "uploads": [
            _file_params("en.json"),
            _file_params(
                "unsupported.exe",
                "application/octet-stream",
            ),
        ],
    }

    successful_upload = {
        "fileName": "en.json",
        "uploadId": UPLOAD_ID,
        "status": "UPLOADING",
        "upload": {
            "url": "https://example.com/upload",
            "fields": {
                "key": "test/en.json",
                "policy": "test-policy",
            },
            "expiresAt": "2026-10-28T20:00:00.000Z",
        },
    }

    rejected_upload = {
        "fileName": "unsupported.exe",
        "error": {
            "code": "UNSUPPORTED_FILE_EXTENSION",
            "message": "Unsupported file extension",
        },
    }

    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "data": {
            "batchId": BATCH_ID,
            "uploads": [
                successful_upload,
                rejected_upload,
            ],
        },
    }

    with patch(
        "lokalise.endpoints.base_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        batch = client_vantage.stage_uploads(PROJECT_ID, params)

    assert isinstance(batch, UploadBatchModel)
    assert batch.batch_id == BATCH_ID
    assert batch.warnings == []

    assert batch.uploads == [
        successful_upload,
        rejected_upload,
    ]

    mock_post.assert_called_once_with(
        client_vantage,
        UPLOAD_PATH,
        params,
    )


def test_stage_uploads_existing_batch(
    client_vantage: ClientVantage,
) -> None:
    params = {
        "batchId": BATCH_ID,
        "uploads": [
            _file_params("fr.json"),
        ],
    }

    staged_upload = {
        "fileName": "fr.json",
        "uploadId": SECOND_UPLOAD_ID,
        "status": "UPLOADING",
        "upload": {
            "url": "https://example.com/upload",
            "fields": {
                "key": "test/fr.json",
                "policy": "test-policy",
            },
            "expiresAt": "2026-10-28T20:00:00.000Z",
        },
    }

    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "data": {
            "batchId": BATCH_ID,
            "uploads": [staged_upload],
        },
    }

    with patch(
        "lokalise.endpoints.base_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        batch = client_vantage.stage_uploads(PROJECT_ID, params)

    assert isinstance(batch, UploadBatchModel)
    assert batch.batch_id == BATCH_ID
    assert batch.uploads == [staged_upload]
    assert batch.warnings == []

    mock_post.assert_called_once_with(
        client_vantage,
        UPLOAD_PATH,
        params,
    )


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
def test_complete_uploads(
    client_vantage: ClientVantage,
    params: dict[str, Any],
) -> None:
    response = Mock(spec=Response)
    response.status_code = 202
    response.headers = {}
    response.text = "null"
    response.json.return_value = None

    with patch(
        "lokalise.endpoints.vantage.uploads_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        result = client_vantage.complete_uploads(
            PROJECT_ID,
            params,
        )

    assert result is None

    mock_post.assert_called_once_with(
        client_vantage,
        COMPLETE_PATH,
        params,
    )
