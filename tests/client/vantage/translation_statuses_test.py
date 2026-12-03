"""
Tests for Vantage API translation status client methods.
"""

import pytest
from lokalise import ClientVantage
from lokalise.models.vantage.translation_status import TranslationStatusModel

PROJECT_ID = "019d29d9-de47-7a57-ac2d-53194197d213"
IMPORT_ID = "01a15477-19e4-4d14-f5d5-481e8ea3dee5"


@pytest.mark.vcr
def test_translation_status(client_vantage: ClientVantage) -> None:
    result = client_vantage.translation_status(PROJECT_ID, IMPORT_ID)

    assert isinstance(result, TranslationStatusModel)
    assert result.project_id == PROJECT_ID
    assert result.import_id == IMPORT_ID
    assert result.status is not None
    assert result.warnings == []

    assert result.project_id == result.raw_data["projectId"]
    assert result.import_id == result.raw_data["importId"]
    assert result.status == result.raw_data["status"]
    assert result.languages == result.raw_data["languages"]

    assert result.languages is not None
    assert len(result.languages) > 0

    for language in result.languages:
        assert isinstance(language["languageId"], str)
        assert isinstance(language["locale"], str)
        assert isinstance(language["status"], str)
