"""
Tests for Vantage API export client methods.
"""

from unittest.mock import Mock, patch

import pytest
from requests import Response

from lokalise import ClientVantage
from lokalise.collections.vantage.exports import ExportsCollection
from lokalise.models.vantage.export import ExportModel
from lokalise.models.vantage.export_download_url import ExportDownloadUrlModel


PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
EXPORT_ID = "01a18300-4673-dba9-f455-e2e7a99e8768"
FAILED_EXPORT_ID = "3fa85f64-5717-4562-b3fc-2c963f66afa6"


@pytest.mark.vcr
def test_exports(client_vantage: ClientVantage) -> None:
    exports = client_vantage.exports(PROJECT_ID)

    assert isinstance(exports, ExportsCollection)
    assert len(exports) > 0
    assert exports.meta_count == len(exports)
    assert list(exports) == exports.items

    for export in exports:
        assert isinstance(export, ExportModel)

        assert export.export_id is not None
        assert export.status is not None
        assert export.created_at is not None

        assert export.export_id == export.raw_data["exportId"]
        assert export.status == export.raw_data["status"]
        assert export.created_at == export.raw_data["createdAt"]
        assert export.total_items_count == export.raw_data.get(
            "totalItemsCount"
        )
        assert export.processed_items_count == export.raw_data.get(
            "processedItemsCount"
        )
        assert export.fail_reason == export.raw_data.get("failReason")

        assert export.warnings == []


@pytest.mark.vcr
def test_exports_pagination(client_vantage: ClientVantage) -> None:
    first_page = client_vantage.exports(
        PROJECT_ID,
        params={
            "limit": 1,
            "filter-status": "COMPLETED",
        },
    )

    assert isinstance(first_page, ExportsCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1
    assert first_page[0].status == "COMPLETED"

    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.exports(
        PROJECT_ID,
        params={
            "limit": 1,
            "after": cursor,
            "filter-status": "COMPLETED",
        },
    )

    assert isinstance(second_page, ExportsCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], ExportModel)
    assert second_page[0].status == "COMPLETED"
    assert second_page[0].export_id != first_page[0].export_id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
        assert second_page.cursor != cursor
    else:
        assert not second_page.has_next_cursor()


@pytest.mark.vcr
def test_export(client_vantage: ClientVantage) -> None:
    exports = client_vantage.exports(
        PROJECT_ID,
        params={
            "limit": 1,
            "filter-status": "COMPLETED",
        },
    )

    assert len(exports) == 1

    export_id = exports[0].export_id

    assert export_id is not None

    export = client_vantage.export(PROJECT_ID, export_id)

    assert isinstance(export, ExportModel)
    assert export.export_id == export_id
    assert export.status == "COMPLETED"
    assert export.created_at is not None
    assert export.total_items_count is not None
    assert export.processed_items_count is not None

    assert export.total_items_count == export.processed_items_count
    assert export.fail_reason is None
    assert export.warnings == []


def test_failed_export(client_vantage: ClientVantage) -> None:
    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "data": {
            "exportId": FAILED_EXPORT_ID,
            "status": "FAILED",
            "createdAt": "2026-10-28T14:30:00.000Z",
            "totalItemsCount": 0,
            "processedItemsCount": 0,
            "failReason": "No content available for export",
        },
    }

    with patch(
        "lokalise.endpoints.base_endpoint.request.get",
        autospec=True,
        return_value=response,
    ) as mock_get:
        export = client_vantage.export(
            PROJECT_ID,
            FAILED_EXPORT_ID,
        )

    assert isinstance(export, ExportModel)
    assert export.export_id == FAILED_EXPORT_ID
    assert export.status == "FAILED"
    assert export.total_items_count == 0
    assert export.processed_items_count == 0
    assert export.fail_reason == "No content available for export"
    assert export.warnings == []

    mock_get.assert_called_once_with(
        client_vantage,
        f"projects/{PROJECT_ID}/exports/{FAILED_EXPORT_ID}",
        None,
    )


@pytest.mark.vcr(
    match_on=["method", "scheme", "host", "port", "path", "query", "body"],
)
def test_create_export(client_vantage: ClientVantage) -> None:
    export = client_vantage.create_export(PROJECT_ID)

    assert isinstance(export, ExportModel)
    assert export.export_id is not None
    assert export.status == "IN_PROGRESS"
    assert export.warnings == []


@pytest.mark.vcr(
    match_on=["method", "scheme", "host", "port", "path", "query", "body"],
)
def test_create_export_with_locales(
    client_vantage: ClientVantage,
) -> None:
    export = client_vantage.create_export(
        PROJECT_ID,
        params={"locales": ["fr"]},
    )

    assert isinstance(export, ExportModel)
    assert export.export_id is not None
    assert export.status == "IN_PROGRESS"
    assert export.warnings == []


def test_export_download_url(client_vantage: ClientVantage) -> None:
    download_url = (
        "https://example.com/exports/archive.zip?token=test-token"
    )

    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "data": {
            "downloadUrl": download_url,
        },
    }

    with patch(
        "lokalise.endpoints.vantage.exports_endpoint.request.get",
        autospec=True,
        return_value=response,
    ) as mock_get:
        result = client_vantage.export_download_url(
            PROJECT_ID,
            EXPORT_ID,
        )

    assert isinstance(result, ExportDownloadUrlModel)
    assert result.download_url == download_url
    assert result.warnings == []

    mock_get.assert_called_once_with(
        client_vantage,
        f"projects/{PROJECT_ID}/exports/{EXPORT_ID}/download-url",
    )

def test_create_export_defaults_to_empty_body(
    client_vantage: ClientVantage,
) -> None:
    response = Mock(spec=Response)
    response.status_code = 202
    response.headers = {}
    response.json.return_value = {
        "data": {
            "exportId": EXPORT_ID,
            "status": "IN_PROGRESS",
        },
    }

    with patch(
        "lokalise.endpoints.base_endpoint.request.post",
        autospec=True,
        return_value=response,
    ) as mock_post:
        export = client_vantage.create_export(PROJECT_ID)

    assert isinstance(export, ExportModel)
    assert export.export_id == EXPORT_ID

    mock_post.assert_called_once_with(
        client_vantage,
        f"projects/{PROJECT_ID}/exports",
        {},
    )