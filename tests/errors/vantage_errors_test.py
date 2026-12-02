"""Tests for Vantage API exceptions and error parsing."""

from typing import Any

import pytest
from lokalise.errors.base import ClientError
from lokalise.errors.vantage import (
    AggregateError,
    VantageError,
    error_from_response,
)


@pytest.fixture
def validation_issue() -> dict[str, Any]:
    """Return a valid validation issue."""
    return {
        "keyword": "required",
        "instancePath": "/data",
        "schemaPath": "#/required",
        "params": {"missingProperty": "name"},
        "message": "must have required property 'name'",
    }


def test_vantage_error():
    """Check exception attributes and inheritance."""
    error = VantageError(
        "Resource not found",
        code="RESOURCE_NOT_FOUND",
        details={"id": "123"},
        status_code=404,
    )

    assert isinstance(error, ClientError)
    assert str(error) == "Resource not found"
    assert error.message == "Resource not found"
    assert error.code == "RESOURCE_NOT_FOUND"
    assert error.details == {"id": "123"}
    assert error.status_code == 404
    assert error.validation_errors is None


def test_vantage_error_defaults():
    """Check optional exception attributes."""
    error = VantageError("Something went wrong", code="UNKNOWN")

    assert error.details is None
    assert error.status_code is None
    assert error.validation_errors is None


@pytest.mark.parametrize(
    ("details", "expected"),
    [
        (None, "Invalid request (Code: BAD_REQUEST)"),
        ({}, "Invalid request (Code: BAD_REQUEST) | Details: {}"),
        (
            {"name": "Куно"},
            'Invalid request (Code: BAD_REQUEST) | Details: {"name": "Куно"}',
        ),
    ],
)
def test_detailed_message(
    details: dict[str, Any] | None,
    expected: str,
):
    """Check detailed message formatting."""
    error = VantageError(
        "Invalid request",
        code="BAD_REQUEST",
        details=details,
    )

    assert error.detailed_message() == expected


def test_error_from_response_single_error():
    """Parse a single error response."""
    error = error_from_response(
        {
            "message": "Resource not found",
            "errorCode": "RESOURCE_NOT_FOUND",
            "details": {"id": "123"},
        },
        status_code=404,
    )

    assert type(error) is VantageError
    assert error.message == "Resource not found"
    assert error.code == "RESOURCE_NOT_FOUND"
    assert error.details == {"id": "123"}
    assert error.status_code == 404


@pytest.mark.parametrize("details", [None, "invalid", [], 123, True])
def test_error_from_response_invalid_details(details: object):
    """Ignore details that are not JSON objects."""
    error = error_from_response(
        {
            "message": "Invalid request",
            "errorCode": "BAD_REQUEST",
            "details": details,
        },
        status_code=400,
    )

    assert error.code == "BAD_REQUEST"
    assert error.details is None


def test_error_from_response_without_details():
    """Parse an error without the optional details field."""
    error = error_from_response(
        {
            "message": "Invalid request",
            "errorCode": "BAD_REQUEST",
        },
        status_code=400,
    )

    assert error.code == "BAD_REQUEST"
    assert error.details is None


def test_error_from_response_multiple_errors():
    """Parse multiple errors and preserve their order."""
    error = error_from_response(
        {
            "errors": [
                {
                    "message": "First error",
                    "errorCode": "FIRST_ERROR",
                    "details": {"field": "name"},
                },
                {
                    "message": "Second error",
                    "errorCode": "SECOND_ERROR",
                },
            ],
        },
        status_code=400,
    )

    assert isinstance(error, AggregateError)
    assert isinstance(error, VantageError)
    assert isinstance(error, ClientError)

    assert error.code == "multiple_errors"
    assert error.status_code == 400
    assert error.details is None
    assert error.validation_errors is None
    assert str(error) == "Vantage API returned 2 error(s)"

    assert isinstance(error.errors, tuple)
    assert len(error.errors) == 2

    first, second = error.errors

    assert first.message == "First error"
    assert first.code == "FIRST_ERROR"
    assert first.details == {"field": "name"}
    assert first.status_code == 400

    assert second.message == "Second error"
    assert second.code == "SECOND_ERROR"
    assert second.details is None
    assert second.status_code == 400


def test_error_from_response_single_aggregate_error():
    """Keep the aggregate exception even with a single error."""
    error = error_from_response(
        {
            "errors": [
                {
                    "message": "Invalid request",
                    "errorCode": "BAD_REQUEST",
                },
            ],
        },
        status_code=400,
    )

    assert isinstance(error, AggregateError)
    assert len(error.errors) == 1
    assert error.errors[0].code == "BAD_REQUEST"
    assert str(error) == "Vantage API returned 1 error(s)"


def test_error_from_response_skips_invalid_errors():
    """Skip malformed entries in the errors array."""
    error = error_from_response(
        {
            "errors": [
                None,
                "invalid",
                123,
                {},
                {"message": "Missing error code"},
                {"errorCode": "MISSING_MESSAGE"},
                {
                    "message": "Invalid error code",
                    "errorCode": 123,
                },
                {
                    "message": "Valid error",
                    "errorCode": "VALID_ERROR",
                },
            ],
        },
        status_code=400,
    )

    assert isinstance(error, AggregateError)
    assert len(error.errors) == 1
    assert error.errors[0].code == "VALID_ERROR"


def test_error_from_response_prefers_aggregate():
    """Prefer the errors array over a top-level error."""
    error = error_from_response(
        {
            "message": "Top-level error",
            "errorCode": "TOP_LEVEL_ERROR",
            "errors": [
                {
                    "message": "Nested error",
                    "errorCode": "NESTED_ERROR",
                },
            ],
        },
        status_code=400,
    )

    assert isinstance(error, AggregateError)
    assert error.errors[0].code == "NESTED_ERROR"


@pytest.mark.parametrize(
    "raw_errors",
    [
        [],
        [None, {}],
        "invalid",
        {},
        None,
    ],
)
def test_error_from_response_falls_back_to_single_error(
    raw_errors: object,
):
    """Fall back to the top-level error if no nested errors are valid."""
    error = error_from_response(
        {
            "errors": raw_errors,
            "message": "Invalid request",
            "errorCode": "BAD_REQUEST",
        },
        status_code=400,
    )

    assert type(error) is VantageError
    assert error.code == "BAD_REQUEST"
    assert error.message == "Invalid request"


INVALID_ERROR_BODIES: list[object] = [
    None,
    "",
    "Internal server error",
    "<html>Bad gateway</html>",
    123,
    True,
    [],
    {},
    {"message": "Missing error code"},
    {"errorCode": "MISSING_MESSAGE"},
    {"message": 123, "errorCode": "INVALID_MESSAGE"},
    {"message": "Invalid code", "errorCode": 123},
    {"errors": []},
    {"errors": [None, {}]},
    {"errors": "invalid"},
]


@pytest.mark.parametrize("body", INVALID_ERROR_BODIES)
def test_error_from_response_unknown_error(body: object) -> None:
    """Return a generic error for unexpected response formats."""
    error = error_from_response(body, status_code=502)

    assert type(error) is VantageError
    assert error.message == "An unknown error occurred"
    assert error.code == "unknown_error"
    assert error.status_code == 502
    assert error.validation_errors is None
    assert error.details == {
        "status": 502,
        "reason": "unexpected response format",
    }


def test_error_from_response_does_not_accept_legacy_code():
    """Only errorCode is recognized as the API error code."""
    error = error_from_response(
        {
            "message": "Invalid request",
            "code": "BAD_REQUEST",
        },
        status_code=400,
    )

    assert error.code == "unknown_error"


def test_aggregate_error_copies_errors():
    """Store errors independently of the original sequence."""
    original = [
        VantageError("First error", code="FIRST_ERROR"),
    ]

    error = AggregateError(original, status_code=400)

    original.append(
        VantageError("Second error", code="SECOND_ERROR"),
    )

    assert isinstance(error.errors, tuple)
    assert len(error.errors) == 1
    assert error.errors[0].code == "FIRST_ERROR"


@pytest.mark.parametrize(
    "code",
    ["VALIDATION_ERROR", "validation_error", "Validation_Error"],
)
def test_validation_errors(
    code: str,
    validation_issue: dict[str, Any],
):
    """Extract validation issues regardless of error code casing."""
    error = VantageError(
        "Validation failed",
        code=code,
        details={"error": [validation_issue]},
        status_code=400,
    )

    assert error.validation_errors == [validation_issue]


def test_validation_errors_optional_message(
    validation_issue: dict[str, Any],
):
    """Accept validation issues without a message."""
    validation_issue.pop("message")

    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details={"error": [validation_issue]},
    )

    assert error.validation_errors == [validation_issue]


@pytest.mark.parametrize(
    "field",
    ["keyword", "instancePath", "schemaPath", "params"],
)
def test_validation_errors_missing_required_field(
    field: str,
    validation_issue: dict[str, Any],
):
    """Discard validation issues missing required fields."""
    validation_issue.pop(field)

    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details={"error": [validation_issue]},
    )

    assert error.validation_errors == []


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("keyword", 123),
        ("instancePath", None),
        ("schemaPath", []),
        ("params", "invalid"),
        ("message", 123),
        ("message", None),
    ],
)
def test_validation_errors_invalid_field(
    field: str,
    value: object,
    validation_issue: dict[str, Any],
):
    """Discard validation issues with invalid field types."""
    validation_issue[field] = value

    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details={"error": [validation_issue]},
    )

    assert error.validation_errors == []


def test_validation_errors_filters_invalid_issues(
    validation_issue: dict[str, Any],
):
    """Preserve valid issues while discarding malformed entries."""
    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details={
            "error": [
                None,
                "invalid",
                123,
                {},
                validation_issue,
            ],
        },
    )

    assert error.validation_errors == [validation_issue]


@pytest.mark.parametrize(
    "details",
    [
        None,
        {},
        {"error": None},
        {"error": "invalid"},
        {"error": {}},
    ],
)
def test_validation_errors_unavailable(
    details: dict[str, Any] | None,
):
    """Return None when validation issues are unavailable."""
    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details=details,
    )

    assert error.validation_errors is None


def test_validation_errors_empty_array():
    """Preserve an empty validation issues array."""
    error = VantageError(
        "Validation failed",
        code="VALIDATION_ERROR",
        details={"error": []},
    )

    assert error.validation_errors == []


def test_validation_errors_ignored_for_other_codes(
    validation_issue: dict[str, Any],
):
    """Only extract validation issues for validation errors."""
    error = VantageError(
        "Something went wrong",
        code="INTERNAL_ERROR",
        details={"error": [validation_issue]},
    )

    assert error.validation_errors is None


def test_error_from_response_aggregate_with_validation_errors(
    validation_issue: dict[str, Any],
):
    """Extract validation issues from nested API errors."""
    error = error_from_response(
        {
            "errors": [
                {
                    "message": "Validation failed",
                    "errorCode": "VALIDATION_ERROR",
                    "details": {"error": [validation_issue]},
                },
                {
                    "message": "Invalid request",
                    "errorCode": "BAD_REQUEST",
                },
            ],
        },
        status_code=400,
    )

    assert isinstance(error, AggregateError)
    assert error.validation_errors is None
    assert error.errors[0].validation_errors == [validation_issue]
    assert error.errors[1].validation_errors is None
