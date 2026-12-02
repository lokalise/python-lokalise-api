"""
Tests for Vantage API content unit client methods.
"""

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.content_units import ContentUnitsCollection
from lokalise.models.vantage.content_unit import ContentUnitModel

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
ITEM_ID = "019d29da-3f21-dad8-0084-175d6fea47d2"


@pytest.mark.vcr
def test_content_units(client_vantage: ClientVantage) -> None:
    """Fetch a collection of content units."""
    units = client_vantage.content_units(PROJECT_ID, ITEM_ID)

    assert isinstance(units, ContentUnitsCollection)
    assert len(units) > 0
    assert units.meta_count == len(units)

    for unit in units:
        assert isinstance(unit, ContentUnitModel)

        assert unit.id is not None
        assert unit.project_id == PROJECT_ID
        assert unit.type is not None
        assert unit.key is not None
        assert unit.position is not None
        assert unit.source_segments_count is not None

        assert unit.position >= 0
        assert unit.source_segments_count >= 0

        # Verify attribute mapping from the original API response.
        assert unit.id == unit.raw_data["id"]
        assert unit.project_id == unit.raw_data["projectId"]
        assert unit.type == unit.raw_data["type"]
        assert unit.key == unit.raw_data["key"]
        assert unit.position == unit.raw_data["position"]
        assert unit.source_segments_count == unit.raw_data["sourceSegmentsCount"]


@pytest.mark.vcr
def test_content_units_pagination(client_vantage: ClientVantage) -> None:
    """Fetch content units using cursor pagination."""
    first_page = client_vantage.content_units(
        PROJECT_ID,
        ITEM_ID,
        params={"limit": 1},
    )

    assert isinstance(first_page, ContentUnitsCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1
    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.content_units(
        PROJECT_ID,
        ITEM_ID,
        params={
            "limit": 1,
            "after": cursor,
        },
    )

    assert isinstance(second_page, ContentUnitsCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], ContentUnitModel)
    assert second_page[0].project_id == PROJECT_ID
    assert second_page[0].id != first_page[0].id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
    else:
        assert not second_page.has_next_cursor()
