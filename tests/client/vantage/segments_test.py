"""
Tests for Vantage API segment client methods.
"""

from unittest.mock import Mock, patch

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.segments import SegmentsCollection
from lokalise.models.vantage.segment import SegmentModel
from requests import Response

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
CONTENT_UNIT_ID = "019d29da-3fee-8fad-b137-bb110afc5af0"
SEGMENT_ID = "019d29da-cd10-9b67-afe8-1fd14d0a5dee"


@pytest.mark.vcr
def test_segments(client_vantage: ClientVantage) -> None:
    segments = client_vantage.segments(PROJECT_ID, CONTENT_UNIT_ID)

    assert isinstance(segments, SegmentsCollection)
    assert len(segments) > 0
    assert segments.meta_count == len(segments)

    for segment in segments:
        assert isinstance(segment, SegmentModel)

        assert segment.id is not None
        assert segment.project_id == PROJECT_ID
        assert segment.content_unit_id == CONTENT_UNIT_ID
        assert segment.content_language_id is not None
        assert segment.number is not None
        assert segment.number >= 0

        assert segment.id == segment.raw_data["id"]
        assert segment.number == segment.raw_data["number"]
        assert segment.value == segment.raw_data.get("value")
        assert segment.status == segment.raw_data.get("status")
        assert segment.last_change_source == segment.raw_data.get("lastChangeSource")
        assert segment.content_language_id == segment.raw_data["contentLanguageId"]
        assert segment.metadata == segment.raw_data.get("metadata")
        assert segment.created_at == segment.raw_data.get("createdAt")
        assert segment.updated_at == segment.raw_data.get("updatedAt")

        assert segment.warnings == []


@pytest.mark.vcr
def test_segments_pagination(client_vantage: ClientVantage) -> None:
    first_page = client_vantage.segments(
        PROJECT_ID,
        CONTENT_UNIT_ID,
        params={"limit": 1},
    )

    assert isinstance(first_page, SegmentsCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1
    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.segments(
        PROJECT_ID,
        CONTENT_UNIT_ID,
        params={
            "limit": 1,
            "after": cursor,
        },
    )

    assert isinstance(second_page, SegmentsCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], SegmentModel)
    assert second_page[0].project_id == PROJECT_ID
    assert second_page[0].content_unit_id == CONTENT_UNIT_ID
    assert second_page[0].id != first_page[0].id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
    else:
        assert not second_page.has_next_cursor()


@pytest.mark.vcr(
    match_on=["method", "scheme", "host", "port", "path", "query", "body"],
)
def test_update_segment(client_vantage: ClientVantage) -> None:
    segment = client_vantage.update_segment(
        PROJECT_ID,
        SEGMENT_ID,
        params={
            "value": "Updated translation",
            "status": "APPROVED",
        },
    )

    assert isinstance(segment, SegmentModel)
    assert segment.id == SEGMENT_ID
    assert segment.project_id == PROJECT_ID
    assert segment.value == "Updated translation"
    assert segment.status == "APPROVED"
    assert segment.warnings == []


def test_update_segment_preserves_warnings(
    client_vantage: ClientVantage,
) -> None:
    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.json.return_value = {
        "data": {
            "id": SEGMENT_ID,
            "projectId": PROJECT_ID,
            "value": "Updated translation",
            "status": "PENDING_REVIEW",
        },
        "warnings": [
            {
                "code": "TEST_WARNING",
                "details": {"field": "value"},
            },
        ],
    }

    params = {"value": "Updated translation"}

    with patch(
        "lokalise.endpoints.base_endpoint.request.patch",
        autospec=True,
        return_value=response,
    ) as mock_patch:
        segment = client_vantage.update_segment(
            PROJECT_ID,
            SEGMENT_ID,
            params=params,
        )

    assert isinstance(segment, SegmentModel)
    assert segment.id == SEGMENT_ID
    assert segment.value == "Updated translation"
    assert segment.status == "PENDING_REVIEW"

    assert segment.warnings == [
        {
            "code": "TEST_WARNING",
            "details": {"field": "value"},
        },
    ]

    mock_patch.assert_called_once_with(
        client_vantage,
        f"projects/{PROJECT_ID}/segments/{SEGMENT_ID}",
        params,
    )
