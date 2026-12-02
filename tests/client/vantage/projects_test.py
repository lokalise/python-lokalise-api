"""
Tests for Vantage API project client methods.
"""

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.projects import ProjectsCollection
from lokalise.models.vantage.project import ProjectModel

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
TEAM_ID = "9ef160a0-d4c7-45f5-ab80-bc9e22e95b12"


@pytest.mark.vcr
def test_project(client_vantage: ClientVantage) -> None:
    project = client_vantage.project(PROJECT_ID)

    assert isinstance(project, ProjectModel)
    assert project.project_id == PROJECT_ID
    assert project.team_id == TEAM_ID
    assert project.name is not None

    assert project.base_language is not None
    assert project.base_language["locale"] == "en"

    assert project.target_languages is not None
    assert len(project.target_languages) > 0
    assert project.target_languages[0]["locale"] == "fr"

    assert project.translation_settings is not None
    assert project.translation_settings["workflowType"] == "AI_HUMAN_REVIEW"

    assert project.project_id == project.raw_data["projectId"]
    assert project.team_id == project.raw_data["teamId"]
    assert project.name == project.raw_data["name"]
    assert project.description == project.raw_data.get("description")
    assert project.base_language == project.raw_data["baseLanguage"]
    assert project.target_languages == project.raw_data["targetLanguages"]
    assert project.translation_settings == project.raw_data["translationSettings"]
    assert project.content_source_type == project.raw_data.get("contentSourceType")
    assert project.content_source_name == project.raw_data.get("contentSourceName")
    assert project.project_type == project.raw_data.get("projectType")

    assert project.warnings == []


@pytest.mark.vcr
def test_projects(client_vantage: ClientVantage) -> None:
    projects = client_vantage.projects(TEAM_ID)

    assert isinstance(projects, ProjectsCollection)
    assert len(projects) > 0
    assert projects.meta_count == len(projects)

    assert list(projects) == projects.items

    for project in projects:
        assert isinstance(project, ProjectModel)
        assert project.project_id is not None
        assert project.team_id == TEAM_ID
        assert project.name is not None

        assert project.project_id == project.raw_data["projectId"]
        assert project.name == project.raw_data["name"]
        assert project.base_language == project.raw_data.get("baseLanguage")
        assert project.target_languages == project.raw_data.get("targetLanguages")


@pytest.mark.vcr
def test_projects_pagination(client_vantage: ClientVantage) -> None:
    first_page = client_vantage.projects(
        TEAM_ID,
        params={"limit": 2},
    )

    assert isinstance(first_page, ProjectsCollection)
    assert len(first_page) == 2
    assert first_page.meta_count == 2
    assert first_page.has_more is True
    assert first_page.has_next_page()
    assert first_page.has_next_cursor()
    assert not first_page.is_last_page()

    cursor = first_page.cursor

    assert cursor is not None
    assert cursor == first_page.next_cursor

    second_page = client_vantage.projects(
        TEAM_ID,
        params={
            "limit": 2,
            "after": cursor,
        },
    )

    assert isinstance(second_page, ProjectsCollection)
    assert 0 < len(second_page) <= 2
    assert second_page.meta_count == len(second_page)

    for project in second_page:
        assert isinstance(project, ProjectModel)
        assert project.team_id == TEAM_ID

    first_page_ids = {project.project_id for project in first_page}
    second_page_ids = {project.project_id for project in second_page}

    assert first_page_ids.isdisjoint(second_page_ids)

    assert second_page.has_next_page() is second_page.has_more
    assert second_page.is_last_page() is not second_page.has_more

    if second_page.has_more:
        assert second_page.has_next_cursor()
        assert second_page.cursor is not None
        assert second_page.cursor != cursor
    else:
        assert not second_page.has_next_cursor()
