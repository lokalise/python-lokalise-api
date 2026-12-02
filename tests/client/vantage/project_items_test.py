"""
Tests for Vantage API project item client methods.
"""

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.project_items import ProjectItemsCollection
from lokalise.models.vantage.project_item import ProjectItemModel

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
ITEM_ID = "019d29da-3f21-dad8-0084-175d6fea47d2"


@pytest.mark.vcr
def test_project_items(client_vantage: ClientVantage) -> None:
    items = client_vantage.project_items(PROJECT_ID)

    assert isinstance(items, ProjectItemsCollection)
    assert len(items) >= 2
    assert items.meta_count == len(items)
    assert list(items) == items.items

    for item in items:
        assert isinstance(item, ProjectItemModel)

        assert item.id is not None
        assert item.project_id == PROJECT_ID
        assert item.name is not None
        assert item.created_at is not None
        assert item.updated_at is not None

        assert item.id == item.raw_data["id"]
        assert item.project_id == item.raw_data["projectId"]
        assert item.name == item.raw_data["name"]
        assert item.created_at == item.raw_data["createdAt"]
        assert item.updated_at == item.raw_data["updatedAt"]

        assert item.warnings == []

    alice = next(item for item in items if item.id == ITEM_ID)

    assert alice.name == "alice.md"
    assert any(item.name == "alice.docx" for item in items)


@pytest.mark.vcr
def test_project_items_pagination(client_vantage: ClientVantage) -> None:
    first_page = client_vantage.project_items(
        PROJECT_ID,
        params={"limit": 1},
    )

    assert isinstance(first_page, ProjectItemsCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1

    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.project_items(
        PROJECT_ID,
        params={
            "limit": 1,
            "after": cursor,
        },
    )

    assert isinstance(second_page, ProjectItemsCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], ProjectItemModel)
    assert second_page[0].project_id == PROJECT_ID
    assert second_page[0].id != first_page[0].id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
        assert second_page.cursor != cursor
    else:
        assert not second_page.has_next_cursor()
