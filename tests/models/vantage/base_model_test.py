import pytest
from lokalise.models.vantage.base_model import VantageModel


def test_from_response_rejects_missing_data() -> None:
    with pytest.raises(
        ValueError,
        match="Vantage response data is missing",
    ):
        VantageModel.from_response({})


@pytest.mark.parametrize("data", [None, "invalid", 123, []])
def test_from_response_rejects_invalid_data(data: object) -> None:
    with pytest.raises(
        TypeError,
        match="Expected 'data' to be a dictionary",
    ):
        VantageModel.from_response({"data": data})


@pytest.mark.parametrize("warnings", [None, "invalid", 123, {}])
def test_from_response_rejects_invalid_warnings(warnings: object) -> None:
    with pytest.raises(
        TypeError,
        match="Expected 'warnings' to be a list",
    ):
        VantageModel.from_response(
            {
                "data": {},
                "warnings": warnings,
            }
        )


def test_from_response_defaults_to_empty_warnings() -> None:
    model = VantageModel.from_response(
        {
            "data": {"id": "test-id"},
        }
    )

    assert model.raw_data == {"id": "test-id"}
    assert model.warnings == []
