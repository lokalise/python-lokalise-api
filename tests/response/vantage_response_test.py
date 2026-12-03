"""
Tests for Vantage API response parsing and error handling.
"""

from unittest.mock import Mock

import pytest
from lokalise.errors.vantage import AggregateError, VantageError
from lokalise.response.base import BaseResponse
from lokalise.response.vantage import VantageResponse
from requests import Response


def test_response_preserves_vantage_meta() -> None:
    response = Mock(spec=Response)
    response.json.return_value = {
        "data": [],
        "meta": {
            "count": 0,
            "cursor": None,
            "hasMore": False,
        },
    }
    response.headers = {}
    response.status_code = 200

    result = VantageResponse(response)

    assert isinstance(result, BaseResponse)
    assert result["data"] == []
    assert result["meta"]["count"] == 0
    assert result["meta"]["cursor"] is None
    assert result["meta"]["hasMore"] is False
    assert "_pagination" not in result
    assert result.status_code == 200

    response.json.assert_called_once_with()


def test_response_preserves_headers() -> None:
    response = Mock(spec=Response)
    response.json.return_value = {"data": []}
    response.headers = {
        "X-Request-Id": "request-id",
        "Content-Type": "application/json",
    }
    response.status_code = 200

    result = VantageResponse(response)

    assert result.headers["x-request-id"] == "request-id"
    assert result.headers["CONTENT-TYPE"] == "application/json"


def test_response_uses_raw_body_when_json_is_invalid() -> None:
    response = Mock(spec=Response)
    response.json.side_effect = ValueError
    response.text = "not json"
    response.headers = {}
    response.status_code = 200

    result = VantageResponse(response)

    assert result["_raw_body"] == "not json"
    assert result.status_code == 200


def test_response_rejects_non_object_json() -> None:
    response = Mock(spec=Response)
    response.json.return_value = ["unexpected", "array"]
    response.status_code = 200
    response.headers = {}

    with pytest.raises(
        TypeError,
        match="Expected API response JSON to be an object",
    ):
        VantageResponse(response)


def test_response_raises_single_error() -> None:
    response = Mock(spec=Response)
    response.json.return_value = {
        "message": "Resource not found",
        "errorCode": "RESOURCE_NOT_FOUND",
        "details": {"id": "123"},
    }
    response.status_code = 404
    response.headers = {}

    with pytest.raises(VantageError) as excinfo:
        VantageResponse(response)

    error = excinfo.value

    assert type(error) is VantageError
    assert error.message == "Resource not found"
    assert error.code == "RESOURCE_NOT_FOUND"
    assert error.status_code == 404
    assert error.details == {"id": "123"}


def test_response_raises_aggregate_error() -> None:
    response = Mock(spec=Response)
    response.json.return_value = {
        "errors": [
            {
                "message": "First error",
                "errorCode": "FIRST_ERROR",
            },
            {
                "message": "Second error",
                "errorCode": "SECOND_ERROR",
            },
        ],
    }
    response.status_code = 400
    response.headers = {}

    with pytest.raises(AggregateError) as excinfo:
        VantageResponse(response)

    error = excinfo.value

    assert error.status_code == 400
    assert error.code == "multiple_errors"
    assert len(error.errors) == 2
    assert error.errors[0].code == "FIRST_ERROR"
    assert error.errors[1].code == "SECOND_ERROR"


def test_response_raises_generic_error_for_invalid_json() -> None:
    response = Mock(spec=Response)
    response.json.side_effect = ValueError
    response.text = "<html>Bad gateway</html>"
    response.status_code = 502
    response.headers = {}

    with pytest.raises(VantageError) as excinfo:
        VantageResponse(response)

    error = excinfo.value

    assert error.code == "unknown_error"
    assert error.status_code == 502
    assert error.message == "An unknown error occurred"


def test_response_raises_api_error_for_non_object_json() -> None:
    response = Mock(spec=Response)
    response.json.return_value = ["unexpected", "array"]
    response.status_code = 500
    response.headers = {}

    with pytest.raises(VantageError) as excinfo:
        VantageResponse(response)

    assert excinfo.value.code == "unknown_error"
    assert excinfo.value.status_code == 500


def test_response_does_not_use_expert_error_flag() -> None:
    response = Mock(spec=Response)
    response.json.return_value = {
        "data": [],
        "error": "Some response attribute",
    }
    response.status_code = 200
    response.headers = {}

    result = VantageResponse(response)

    assert result["error"] == "Some response attribute"
    assert result.status_code == 200


def test_response_handles_empty_body() -> None:
    response = Mock(spec=Response)
    response.json.side_effect = ValueError
    response.text = ""
    response.status_code = 204
    response.headers = {}

    result = VantageResponse(response)

    assert result["_raw_body"] == ""
    assert result.status_code == 204


def test_accepts_null_response_with_status_202() -> None:
    response = Mock(spec=Response)
    response.status_code = 202
    response.headers = {}
    response.text = "null"
    response.json.return_value = None

    result = VantageResponse(response)

    assert result == {}
    assert result.status_code == 202


def test_rejects_null_response_with_status_200() -> None:
    response = Mock(spec=Response)
    response.status_code = 200
    response.headers = {}
    response.text = "null"
    response.json.return_value = None

    with pytest.raises(
        TypeError,
        match="Expected API response JSON to be an object",
    ):
        VantageResponse(response)
