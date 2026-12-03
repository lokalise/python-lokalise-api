"""
Tests for Vantage API project language client methods.
"""

import pytest
from lokalise import ClientVantage
from lokalise.collections.vantage.project_languages import (
    ProjectLanguagesCollection,
)
from lokalise.models.vantage.project_language import ProjectLanguageModel

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
LANGUAGE_ID = "019d29d9-de52-7ba2-87c6-b5355ebf9c72"


@pytest.mark.vcr
def test_project_languages(client_vantage: ClientVantage) -> None:
    languages = client_vantage.project_languages(PROJECT_ID)

    assert isinstance(languages, ProjectLanguagesCollection)
    assert len(languages) >= 2
    assert list(languages) == languages.items

    for language in languages:
        assert isinstance(language, ProjectLanguageModel)

        assert language.language_id == language.raw_data["languageId"]
        assert language.locale == language.raw_data["locale"]
        assert language.language_name == language.raw_data["languageName"]
        assert language.is_rtl == language.raw_data["isRtl"]

        assert isinstance(language.is_rtl, bool)
        assert language.warnings == []

    english = next(language for language in languages if language.locale == "en")

    assert english.language_id == LANGUAGE_ID
    assert english.language_name == "English"
    assert english.is_rtl is False

    assert any(language.locale == "fr" for language in languages)
