"""
Tests for Vantage API task client methods.
"""

import pytest
from typing import cast

from lokalise import ClientVantage
from lokalise.collections.vantage.tasks import TasksCollection
from lokalise.models.vantage.task import TaskModel


PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
TEAM_ID = "9ef160a0-d4c7-45f5-ab80-bc9e22e95b12"


@pytest.mark.vcr
def test_tasks(client_vantage: ClientVantage) -> None:
    tasks = client_vantage.tasks(TEAM_ID, PROJECT_ID)

    assert isinstance(tasks, TasksCollection)
    assert len(tasks) > 0
    assert tasks.meta_count == len(tasks)
    assert list(tasks) == tasks.items

    for task in tasks:
        assert isinstance(task, TaskModel)

        assert task.id is not None
        assert task.public_id is not None
        assert task.title is not None
        assert task.type is not None
        assert task.status is not None
        assert task.created_at is not None

        assert task.id == task.raw_data["id"]
        assert task.public_id == task.raw_data["publicId"]
        assert task.title == task.raw_data["title"]
        assert task.type == task.raw_data["type"]
        assert task.status == task.raw_data["status"]
        assert task.description == task.raw_data.get("description")
        assert task.task_assignments == task.raw_data["taskAssignments"]
        assert task.due_date == task.raw_data.get("dueDate")
        assert task.created_at == task.raw_data["createdAt"]
        assert task.requested_by == task.raw_data.get("requestedBy")

        assert isinstance(task.task_assignments, list)
        assert task.warnings == []

    task = tasks[0]

    assert task.id == "01a183e0-d198-7cda-adaf-3caba50aec6b"
    assert task.public_id == "RE-17"
    assert task.title == "vantage-ruby-96416bbdbb7d"
    assert task.type == "review"
    assert task.status == "created"
    assert task.description is None
    assert task.due_date == "2026-11-02T23:59:59.000Z"
    assert task.created_at == "2026-10-28T18:58:31.459Z"
    assert task.requested_by is None

    assert task.task_assignments == [
        {
            "languageId": "019d29d9-de52-7ba2-87c6-b5355efd2aa7",
            "assignees": [
                {
                    "contributorId": "01655d20-5648-7d1e-8dd7-6206606b7818",
                    "type": "user",
                },
            ],
            "progress": {
                "completedUnits": 0,
                "totalUnits": 2,
                "completedWords": 0,
                "totalWords": 8,
            },
            "segments": [],
        },
    ]

    assert tasks[1].public_id == "RE-16"


@pytest.mark.vcr
def test_tasks_pagination(client_vantage: ClientVantage) -> None:
    first_page = client_vantage.tasks(
        TEAM_ID,
        PROJECT_ID,
        params={
            "limit": 1,
            "include-segments": "true",
        },
    )

    assert isinstance(first_page, TasksCollection)
    assert len(first_page) == 1
    assert first_page.meta_count == 1
    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.tasks(
        TEAM_ID,
        PROJECT_ID,
        params={
            "limit": 1,
            "after": cursor,
            "include-segments": "true",
        },
    )

    assert isinstance(second_page, TasksCollection)
    assert len(second_page) == 1
    assert second_page.meta_count == 1

    assert isinstance(second_page[0], TaskModel)
    assert second_page[0].id != first_page[0].id

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
        assert second_page.cursor != cursor
    else:
        assert not second_page.has_next_cursor()

    assignments = second_page[0].task_assignments

    assert assignments is not None

    for assignment in assignments:
        raw_segments: object = assignment["segments"]

        assert isinstance(raw_segments, list)

        segments = cast(list[object], raw_segments)

        for segment in segments:
            assert isinstance(segment, dict)

            typed_segment = cast(dict[str, object], segment)

            assert "id" in typed_segment
            assert "unitId" in typed_segment
            assert "status" in typed_segment
            assert "completedAt" in typed_segment