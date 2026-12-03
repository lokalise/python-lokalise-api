"""
End-to-end tests for the Vantage upload and import workflow.
"""

import base64
import hashlib
import os
import time
from dataclasses import dataclass
from typing import Any, Protocol, cast
from urllib.parse import urlsplit

import pytest
import requests
from lokalise import ClientVantage
from lokalise.models.vantage.import_model import ImportModel
from lokalise.models.vantage.translation_status import TranslationStatusModel
from lokalise.models.vantage.upload import UploadModel
from lokalise.models.vantage.upload_batch import UploadBatchModel

PROJECT_ID = os.getenv(
    "LOKALISE_VANTAGE_PROJECT_ID",
    "019d29d9-de47-7a57-ac2d-53194197d213",
)

POLL_TIMEOUT = 180
POLL_INTERVAL = 3

FAILED_STATUSES = {
    "UPLOAD_FAILED",
    "IMPORT_FAILED",
}


class _Cassette(Protocol):
    @property
    def write_protected(self) -> bool: ...


@dataclass(frozen=True)
class UploadFile:
    file_name: str
    mime_type: str
    content: bytes

    def checksum(self) -> str:
        return hashlib.md5(
            self.content,
            usedforsecurity=False,
        ).hexdigest()

    def checksum_base64(self) -> str:
        digest = hashlib.md5(
            self.content,
            usedforsecurity=False,
        ).digest()

        return base64.b64encode(digest).decode("ascii")

    def stage_params(self) -> dict[str, Any]:
        return {
            "fileName": self.file_name,
            "mimeType": self.mime_type,
            "size": len(self.content),
            "checksum": self.checksum(),
        }


FILES = (
    UploadFile(
        file_name="vantage-python-sdk-test.md",
        mime_type="text/markdown",
        content=b"# Vantage SDK test\n\nHello from the Python SDK!\n",
    ),
    UploadFile(
        file_name="vantage-python-sdk-test.html",
        mime_type="text/html",
        content=(
            b"<!DOCTYPE html><html><body>"
            b"<h1>Vantage SDK test</h1>"
            b"<p>Hello from the Python SDK!</p>"
            b"</body></html>"
        ),
    ),
)


def _upload_to_s3(
    staged_upload: dict[str, Any],
    file: UploadFile,
) -> None:
    """Upload file contents using a presigned S3 POST form."""
    raw_target: object = staged_upload["upload"]

    assert isinstance(raw_target, dict)

    target = cast(dict[str, object], raw_target)

    url = target["url"]
    raw_fields = target["fields"]

    assert isinstance(url, str)
    assert isinstance(raw_fields, dict)

    host = urlsplit(url).hostname or ""

    if urlsplit(url).scheme != "https":
        pytest.fail("Expected an HTTPS upload URL")

    if not (
        host.endswith(".amazonaws.com")
        or host.endswith(".amazonaws.com.cn")
        or host == "s3-upload.invalid"
    ):
        pytest.fail("Unexpected S3 upload host")

    fields = {
        key: str(value)
        for key, value in cast(
            dict[str, object],
            raw_fields,
        ).items()
    }

    assert fields["Content-MD5"] == file.checksum_base64()

    fields.setdefault("Content-Type", file.mime_type)

    response = requests.post(
        url,
        data=fields,
        files={
            "file": (
                file.file_name,
                file.content,
                file.mime_type,
            ),
        },
        timeout=(15, 60),
        allow_redirects=False,
    )

    assert response.status_code == 204


def _wait_for_uploads(
    client: ClientVantage,
    batch_id: str,
    upload_ids: set[str],
    *,
    target: str,
    replaying: bool,
) -> list[UploadModel]:
    """Wait until all expected uploads reach the target status."""
    deadline = time.monotonic() + POLL_TIMEOUT
    max_attempts = POLL_TIMEOUT // POLL_INTERVAL + 1

    items: list[UploadModel] = []

    for _ in range(max_attempts):
        uploads = client.uploads(
            PROJECT_ID,
            params={"filter-batch-id": batch_id},
        )

        items = [upload for upload in uploads if upload.upload_id in upload_ids]

        for upload in items:
            if upload.status in FAILED_STATUSES:
                pytest.fail(f"Upload {upload.file_name} failed: " f"{upload.error!r}")

        found_ids = {upload.upload_id for upload in items}

        if found_ids == upload_ids and all(upload.status == target for upload in items):
            return items

        if time.monotonic() >= deadline:
            break

        if not replaying:
            time.sleep(POLL_INTERVAL)

    states = {upload.file_name: upload.status for upload in items}

    pytest.fail(f"Timed out waiting for {target}. " f"Current upload states: {states}")


@pytest.mark.vcr(
    match_on=[
        "method",
        "scheme",
        "host",
        "port",
        "path",
        "query",
        "body",
    ],
)
def test_upload_import(
    client_vantage: ClientVantage,
    vcr: _Cassette | None,
) -> None:
    assert vcr is not None, "VCR must be enabled for this test"

    replaying = vcr.write_protected

    if not replaying:
        assert os.getenv("LOKALISE_API_TOKEN"), "A real API token is required to record this test"

    files = {file.file_name: file for file in FILES}

    # Step 1: Stage the files.
    batch = client_vantage.stage_uploads(
        PROJECT_ID,
        params={
            "uploads": [file.stage_params() for file in FILES],
        },
    )

    assert isinstance(batch, UploadBatchModel)
    assert batch.batch_id is not None
    assert batch.uploads is not None
    assert len(batch.uploads) == len(FILES)
    assert batch.warnings == []

    batch_id = batch.batch_id
    upload_ids: set[str] = set()
    staged_names: set[str] = set()

    # Step 2: Upload the actual file contents to S3.
    for staged_upload in batch.uploads:
        assert staged_upload.get("error") is None

        file_name: object = staged_upload["fileName"]
        upload_id: object = staged_upload["uploadId"]

        assert isinstance(file_name, str)
        assert isinstance(upload_id, str)

        assert file_name in files
        assert staged_upload["status"] == "UPLOADING"

        _upload_to_s3(
            staged_upload,
            files[file_name],
        )

        upload_ids.add(upload_id)
        staged_names.add(file_name)

    assert len(upload_ids) == len(FILES)
    assert staged_names == set(files)

    # Step 3: Mark the uploads as complete.
    completed = client_vantage.complete_uploads(
        PROJECT_ID,
        params={"batchId": batch_id},
    )

    assert completed is None

    # Step 4: Wait for the files to be processed.
    uploaded = _wait_for_uploads(
        client_vantage,
        batch_id,
        upload_ids,
        target="UPLOADED",
        replaying=replaying,
    )

    assert len(uploaded) == len(FILES)

    for upload in uploaded:
        assert isinstance(upload, UploadModel)
        assert upload.batch_id == batch_id
        assert upload.status == "UPLOADED"
        assert upload.item_id is None
        assert upload.error is None

    # Step 5: Create an import.
    imported = client_vantage.create_import(
        PROJECT_ID,
        params={"batchId": batch_id},
    )

    assert isinstance(imported, ImportModel)
    assert imported.import_id is not None
    assert imported.warnings == []

    # Step 6: Wait until the files have been imported.
    imported_uploads = _wait_for_uploads(
        client_vantage,
        batch_id,
        upload_ids,
        target="IMPORTED",
        replaying=replaying,
    )

    assert len(imported_uploads) == len(FILES)

    for upload in imported_uploads:
        assert upload.batch_id == batch_id
        assert upload.status == "IMPORTED"
        assert upload.item_id is not None
        assert upload.error is None

    # Step 7: Fetch the translation status.
    translation = client_vantage.translation_status(
        PROJECT_ID,
        imported.import_id,
    )

    assert isinstance(translation, TranslationStatusModel)
    assert translation.project_id == PROJECT_ID
    assert translation.import_id == imported.import_id
    assert translation.status is not None
    assert translation.languages is not None
    assert len(translation.languages) > 0

    for language in translation.languages:
        assert isinstance(language["languageId"], str)
        assert isinstance(language["locale"], str)
        assert isinstance(language["status"], str)
