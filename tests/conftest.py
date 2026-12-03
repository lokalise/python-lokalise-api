"""
Contains fixture functions for the tests.
"""

import json
import os
from collections.abc import MutableMapping
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlsplit

import lokalise
import pytest
from dotenv import find_dotenv, load_dotenv

load_dotenv(find_dotenv())


FILTERED_RESPONSE_HEADERS = {
    "set-cookie",
    "date",
    "expires",
    "x-lokalise-process-id",
    "x-ratelimit-remaining",
    "x-ratelimit-reset",
}

FILTERED_S3_URL = "https://s3-upload.invalid/"

SAFE_S3_FIELDS = {
    "content-type",
    "content-md5",
}


class _VcrRequest(Protocol):
    method: str
    uri: str
    body: bytes | str | None
    headers: MutableMapping[str, str]


class _ReqWithPath(Protocol):
    path: Path


def scrub_s3_response(
    response: dict[str, Any],
) -> dict[str, Any]:
    """Remove signed S3 upload credentials from recorded responses."""
    headers = cast(dict[str, Any], response["headers"])
    header_names = {name.lower() for name in headers}

    # S3 error responses may echo signing information.
    if header_names & {"x-amz-request-id", "x-amz-id-2"}:
        response["body"] = {"string": b""}
        response["headers"] = {"Content-Length": ["0"]}
        return response

    body = cast(dict[str, Any], response["body"])
    raw_body: object = body.get("string")

    if not isinstance(raw_body, (str, bytes)):
        return response

    try:
        payload: object = json.loads(raw_body)
    except (ValueError, UnicodeDecodeError):
        return response

    if not isinstance(payload, dict):
        return response

    payload_dict = cast(dict[str, Any], payload)
    data: object = payload_dict.get("data")

    if not isinstance(data, dict):
        return response

    data_dict = cast(dict[str, Any], data)
    raw_uploads: object = data_dict.get("uploads")

    if not isinstance(raw_uploads, list):
        return response

    uploads = cast(list[object], raw_uploads)
    modified = False

    for entry in uploads:
        if not isinstance(entry, dict):
            continue

        upload = cast(dict[str, Any], entry)
        raw_target: object = upload.get("upload")

        if not isinstance(raw_target, dict):
            continue

        target = cast(dict[str, Any], raw_target)
        raw_fields: object = target.get("fields")

        if not isinstance(raw_fields, dict):
            continue

        fields = cast(dict[str, Any], raw_fields)

        for key in fields:
            if key.lower() not in SAFE_S3_FIELDS:
                fields[key] = "FILTERED"

        target["url"] = FILTERED_S3_URL
        modified = True

    if modified:
        encoded = json.dumps(payload_dict).encode("utf-8")
        body["string"] = encoded

        for name in list(headers):
            if name.lower() == "content-length":
                headers.pop(name)

        headers["Content-Length"] = [str(len(encoded))]

    return response


def scrub_s3_request(request: _VcrRequest) -> _VcrRequest:
    """Remove signed S3 multipart data from recorded requests."""
    host = urlsplit(request.uri).hostname or ""
    content_type = request.headers.get("Content-Type", "")

    is_s3 = host.endswith(".amazonaws.com") or host.endswith(".amazonaws.com.cn")

    is_filtered = request.uri == FILTERED_S3_URL

    if request.method != "POST":
        return request

    if not is_filtered and not (is_s3 and content_type.lower().startswith("multipart/form-data")):
        return request

    request.uri = FILTERED_S3_URL
    request.body = b"FILTERED_S3_MULTIPART"

    request.headers.clear()
    request.headers["Content-Type"] = "application/octet-stream"
    request.headers["Content-Length"] = str(len(request.body))

    return request


def scrub_response_headers(response: dict[str, Any]) -> dict[str, Any]:
    """Remove sensitive headers before saving a response to a cassette."""
    headers = response.get("headers")

    if not isinstance(headers, dict):
        return response

    typed_headers = cast(dict[str, Any], headers)

    for header_name in list(typed_headers):
        if header_name.lower() in FILTERED_RESPONSE_HEADERS:
            typed_headers.pop(header_name)

    return response


@pytest.fixture(scope="module")
def vcr_config() -> dict[str, Any]:
    """Configuration for the VCR module."""
    return {
        "filter_headers": [
            ("x-api-token", "FILTERED"),
            ("Authorization", "FILTERED"),
        ],
        "filter_post_data_parameters": [
            "client_secret",
            "client_id",
            "refresh_token",
            "code",
        ],
        "before_record_request": scrub_s3_request,
        "before_record_response": [
            scrub_response_headers,
            scrub_s3_response,
        ],
        "decode_compressed_response": True,
        "record_on_exception": False,
    }


@pytest.fixture(scope="module")
def vcr_cassette_dir(request: _ReqWithPath) -> str:
    """Sets the path to save cassettes to."""
    relative_path = request.path.relative_to(Path("tests").resolve())
    cassette_dir = Path("tests/cassettes") / relative_path.with_suffix("")

    return str(cassette_dir)


@pytest.fixture(scope="module")
def screenshot_data() -> str:
    path = Path("tests/fixtures/screenshot_base64.txt")

    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return ""


@pytest.fixture
def client() -> lokalise.Client:
    token = os.getenv("LOKALISE_API_TOKEN") or "DUMMY_API_TOKEN"
    return lokalise.Client(token)


@pytest.fixture
def clientv1() -> lokalise.ClientV1:
    token = os.getenv("LOKALISE_API_TOKEN") or "DUMMY_API_TOKEN"
    return lokalise.ClientV1(token)


@pytest.fixture
def client_vantage() -> lokalise.ClientVantage:
    """Create a Vantage API client."""
    token = os.getenv("LOKALISE_API_TOKEN") or "DUMMY_VANTAGE_API_TOKEN"
    return lokalise.ClientVantage(token)


@pytest.fixture
def oauth_client() -> lokalise.OAuthClient:
    token = os.getenv("OAUTH2_TOKEN") or "DUMMY_OAUTH2_TOKEN"
    return lokalise.OAuthClient(
        token,
        connect_timeout=4,
        read_timeout=2,
        enable_compression=True,
    )


@pytest.fixture
def auth_client() -> lokalise.Auth:
    client_id = os.getenv("OAUTH2_CLIENT_ID") or "DUMMY_OAUTH2_CLIENT_ID"
    client_secret = os.getenv("OAUTH2_CLIENT_SECRET") or "DUMMY_OAUTH2_CLIENT_SECRET"

    return lokalise.Auth(client_id, client_secret)
