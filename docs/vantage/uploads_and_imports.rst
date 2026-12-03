.. _vantage-uploads-and-imports:

Uploading and importing files
=============================

With Lokalise Vantage, uploading a file and importing it into a project
are separate operations. Before translation can begin, you need to
register your files, transfer their contents to storage, and let
Lokalise process and import them.

In this guide, we'll walk through the entire workflow using the Python
SDK and the ``requests`` library. We'll upload two files, import them
into a Vantage project, and check their translation progress.

For individual SDK method signatures, see :doc:`uploads`,
:doc:`imports`, and :doc:`translation_statuses`.


Understanding the workflow
--------------------------

Uploading and importing files involves the following steps:

1. Register files using ``client.stage_uploads()``.
2. Send the file contents directly to S3 using the returned upload targets.
3. Notify Lokalise using ``client.complete_uploads()``.
4. Poll ``client.uploads()`` until the files are ready for import.
5. Start an import using ``client.create_import()``.
6. Poll ``client.uploads()`` until the import finishes.
7. Check translation progress using ``client.translation_status()``.

The SDK handles communication with the Lokalise API. The actual file
transfer to S3 is performed separately using an HTTP client.


Prerequisites
-------------

Before running the example, make sure you have:

* A Lokalise API token.
* Access to a file-based Vantage project.
* Permission to upload and import files into that project.
* The Python Lokalise SDK and the ``requests`` library installed.

Set the following environment variables:

* ``LOKALISE_API_TOKEN``: Your Lokalise API token.
* ``LOKALISE_VANTAGE_PROJECT_ID``: ID of your Vantage project.

.. warning::

    This example creates real content in your project and may trigger
    translation usage. We recommend running it against a test project.


Preparing the files
-------------------

Let's start by importing the required modules and initializing the client:

.. code-block:: python

    import base64
    import hashlib
    import os
    import time
    from dataclasses import dataclass
    from urllib.parse import urlsplit
    from uuid import uuid4

    import requests

    from lokalise import ClientVantage
    from lokalise.models.vantage.upload import UploadModel

    project_id = os.environ["LOKALISE_VANTAGE_PROJECT_ID"]

    client = ClientVantage(
        os.environ["LOKALISE_API_TOKEN"],
        connect_timeout=15,
        read_timeout=60,
    )

For this example, we'll generate two small files in memory. If you
already have files on disk, you can read their contents using
``Path.read_bytes()`` instead.

To keep the file metadata and contents together, we'll define a small
data class:

.. code-block:: python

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

We need two representations of the same MD5 checksum:

* A hexadecimal string when registering a file with Lokalise.
* A Base64-encoded binary digest when checking the signed S3 form.

MD5 is used here to verify file integrity, not for cryptographic security.

Next, let's prepare our Markdown and HTML files:

.. code-block:: python

    suffix = uuid4().hex[:12]

    files = [
        UploadFile(
            file_name=f"vantage-test-{suffix}.md",
            mime_type="text/markdown",
            content=b"# Hello\n\nHello from the Python SDK!\n",
        ),
        UploadFile(
            file_name=f"vantage-test-{suffix}.html",
            mime_type="text/html",
            content=(
                b"<!DOCTYPE html><html><body>"
                b"<h1>Hello</h1>"
                b"<p>Hello from the Python SDK!</p>"
                b"</body></html>"
            ),
        ),
    ]

    files_by_name = {
        file.file_name: file
        for file in files
    }

We generate unique file names so that repeated runs of the example
don't unintentionally replace previously imported content.


Step 1: Register the files
--------------------------

Before transferring any file contents, we need to register the files
with Lokalise. For each file, provide its name, MIME type, size in bytes,
and hexadecimal MD5 checksum.

.. code-block:: python

    batch = client.stage_uploads(
        project_id,
        params={
            "uploads": [
                {
                    "fileName": file.file_name,
                    "mimeType": file.mime_type,
                    "size": len(file.content),
                    "checksum": file.checksum(),
                }
                for file in files
            ],
        },
    )

    batch_id = batch.batch_id

    if not batch_id or batch.uploads is None:
        raise RuntimeError("Invalid upload batch response")

    print(f"Batch ID: {batch_id}")

The method returns an ``UploadBatchModel``. Its ``batch_id`` identifies
the batch, while ``uploads`` contains the registration results for
individual files.

A successful entry includes an ``uploadId`` and an ``upload`` object.
The latter contains a temporary S3 URL, signed form fields, and an
expiration timestamp.

Keep in mind that an individual file may be rejected even when the
overall API request succeeds. Always inspect the registration results
before proceeding:

.. code-block:: python

    for item in batch.uploads:
        if item.get("error"):
            raise RuntimeError(
                f"Cannot stage {item['fileName']}: {item['error']}"
            )

    staged_names = {
        item["fileName"]
        for item in batch.uploads
    }

    if (
        len(batch.uploads) != len(files)
        or staged_names != set(files_by_name)
    ):
        raise RuntimeError("Unexpected staging results")

In this example, we stop if any file is rejected. Depending on your
application, you may prefer to continue with successfully registered
files instead.

.. important::

    At this point, no file contents have been transferred.
    The upload targets only authorize the subsequent transfer to S3.


Step 2: Upload the file contents to S3
--------------------------------------

Now that we have the upload targets, we can transfer the actual files.

Each target contains the URL and form fields required to construct a
multipart POST request. These fields contain temporary authorization
information, so don't modify them or write them to application logs.

We'll define a helper function that performs the transfer:

.. code-block:: python

    def upload_to_s3(staged_upload, file: UploadFile) -> None:
        target = staged_upload["upload"]
        url = target["url"]

        parsed_url = urlsplit(url)
        host = parsed_url.hostname or ""

        if parsed_url.scheme != "https":
            raise RuntimeError("Expected an HTTPS upload URL")

        if not host.endswith(
            (".amazonaws.com", ".amazonaws.com.cn")
        ):
            raise RuntimeError("Unexpected S3 upload host")

        fields = dict(target["fields"])

        if fields.get("Content-MD5") != file.checksum_base64():
            raise RuntimeError(
                f"Checksum mismatch for {file.file_name}"
            )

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

        if response.status_code != 204:
            raise RuntimeError(
                f"S3 upload failed for {file.file_name}: "
                f"HTTP {response.status_code}"
            )

There are a few things worth noting here:

* ``data`` contains the signed form fields returned by Lokalise.
* ``files`` contains the actual binary file contents.
* The multipart file part must be named ``file``.
* ``requests`` generates the multipart Content-Type header and boundary.
* The Lokalise API token is not sent to S3.
* A successful transfer in this workflow returns HTTP 204.

Let's upload every registered file and collect its upload ID:

.. code-block:: python

    upload_ids: set[str] = set()

    for item in batch.uploads:
        file = files_by_name[item["fileName"]]

        upload_to_s3(item, file)

        upload_ids.add(item["uploadId"])

        print(f"Uploaded to S3: {file.file_name}")

    if len(upload_ids) != len(files):
        raise RuntimeError("Unexpected number of upload IDs")

Remember that upload targets expire. If a target is no longer valid,
register the file again to obtain a new one.


Step 3: Complete the uploads
----------------------------

Once all files have been transferred to S3, notify Lokalise that the
batch is ready for processing:

.. code-block:: python

    client.complete_uploads(
        project_id,
        params={"batchId": batch_id},
    )

The method returns ``None`` after a successful request. However, this
does not mean the files are immediately ready for import.

Lokalise still needs to validate and process their contents, which
happens asynchronously.

You can also complete individual uploads instead of the entire batch:

.. code-block:: python

    client.complete_uploads(
        project_id,
        params={
            "uploads": [
                {"uploadId": upload_id}
                for upload_id in upload_ids
            ],
        },
    )

Choose one of these approaches. There is no need to call both.

.. important::

    Only complete uploads after their file contents have successfully
    reached S3.


Step 4: Wait until the files are ready
--------------------------------------

To monitor processing progress, use ``client.uploads()`` with the
``filter-batch-id`` parameter.

During the upload and import workflow, a file may have one of the
following statuses:

.. list-table::
    :header-rows: 1
    :widths: 30 70

    * - Status
      - Meaning
    * - ``UPLOADING``
      - The file has not finished upload processing.
    * - ``UPLOADED``
      - The file is ready to be imported.
    * - ``UPLOAD_FAILED``
      - Upload processing has failed.
    * - ``IMPORTING``
      - The file is being added to the project.
    * - ``IMPORTED``
      - The file is available as a project item.
    * - ``IMPORT_FAILED``
      - Import processing has failed.

Rather than implementing separate polling logic for upload processing
and import processing, let's create a reusable helper:

.. code-block:: python

    def wait_for_uploads(
        client: ClientVantage,
        project_id: str,
        batch_id: str,
        upload_ids: set[str],
        *,
        target: str,
        timeout: float = 180,
        interval: float = 3,
    ) -> list[UploadModel]:
        deadline = time.monotonic() + timeout

        while True:
            uploads = client.uploads(
                project_id,
                params={
                    "filter-batch-id": batch_id,
                    "limit": 100,
                },
            )

            items = [
                upload
                for upload in uploads
                if upload.upload_id in upload_ids
            ]

            for upload in items:
                if upload.status in {
                    "UPLOAD_FAILED",
                    "IMPORT_FAILED",
                }:
                    raise RuntimeError(
                        f"{upload.file_name} failed: "
                        f"{upload.error}"
                    )

            found_ids = {
                upload.upload_id
                for upload in items
            }

            if found_ids == upload_ids and all(
                upload.status == target
                for upload in items
            ):
                return items

            remaining = deadline - time.monotonic()

            if remaining <= 0:
                states = {
                    upload.file_name: upload.status
                    for upload in items
                }

                raise TimeoutError(
                    f"Timed out waiting for {target}: {states}"
                )

            time.sleep(min(interval, remaining))

The helper waits for every expected upload to reach the requested status.
It also detects failures and stops polling once the timeout is reached.

We use a monotonic clock to measure elapsed time, so changes to the
system clock won't affect the polling deadline.

Now we can wait until both files reach ``UPLOADED``:

.. code-block:: python

    uploaded = wait_for_uploads(
        client,
        project_id,
        batch_id,
        upload_ids,
        target="UPLOADED",
    )

    for upload in uploaded:
        print(
            f"Ready: {upload.file_name}, "
            f"words: {upload.word_count}, "
            f"locale: {upload.locale}"
        )

At this stage, Lokalise has processed the files and determined their
word counts and detected locales.

.. note::

    For simplicity, this helper assumes all uploads in the batch fit
    on a single page of up to 100 records. When working with larger
    batches, retrieve additional pages using cursor pagination.
    See :ref:`vantage-getting-started` for details.


Step 5: Import the files
------------------------

Once the files are ready, we can import them into the project:

.. code-block:: python

    result = client.create_import(
        project_id,
        params={"batchId": batch_id},
    )

    import_id = result.import_id

    if not import_id:
        raise RuntimeError("Import ID is missing")

    print(f"Import ID: {import_id}")

The method returns an ``ImportModel`` containing the identifier of
the newly created import.

Alternatively, you can import selected files from the batch:

.. code-block:: python

    result = client.create_import(
        project_id,
        params={
            "uploads": [
                {"uploadId": upload_id}
                for upload_id in upload_ids
            ],
        },
    )

All selected uploads must belong to the same batch.

As with upload processing, importing is asynchronous. Receiving an
import ID means the request has been accepted, not that the files
are already available in the project.


Step 6: Wait for the import to finish
-------------------------------------

We can reuse our polling helper, this time waiting for the
``IMPORTED`` status:

.. code-block:: python

    imported = wait_for_uploads(
        client,
        project_id,
        batch_id,
        upload_ids,
        target="IMPORTED",
    )

    for upload in imported:
        print(
            f"Imported: {upload.file_name}, "
            f"item ID: {upload.item_id}"
        )

Each imported upload now has an ``item_id`` identifying the
corresponding project item.

You can use this identifier to retrieve the content units of
the imported file:

.. code-block:: python

    for upload in imported:
        if upload.item_id is None:
            continue

        units = client.content_units(
            project_id,
            upload.item_id,
        )

        for unit in units:
            print(unit.key)

Translation starts according to the project's configuration.
There is no need to send a separate translation request.


Step 7: Check translation progress
-----------------------------------

Finally, let's retrieve the translation status associated with
our import:

.. code-block:: python

    translation = client.translation_status(
        project_id,
        import_id,
    )

    print(f"Translation status: {translation.status}")

    for language in translation.languages or []:
        print(
            f"{language['locale']}: "
            f"{language['status']}"
        )

The returned ``TranslationStatusModel`` provides the overall
translation status as well as individual language statuses.

For example, if the project has French as a target language,
you might see the following output:

.. code-block:: text

    Translation status: TRANSLATING
    fr: TRANSLATING

Import completion and translation completion are different milestones.
Even though all files have been imported, translation and any required
human review may still be in progress.

You can periodically call ``translation_status()`` to monitor the
remaining work.


Handling errors
---------------

API requests may raise a ``VantageError`` or an ``AggregateError``.
Both exception types are available in ``lokalise.errors.vantage``.

For example:

.. code-block:: python

    from lokalise.errors.vantage import VantageError

    try:
        result = client.create_import(
            project_id,
            params={"batchId": batch_id},
        )
    except VantageError as exc:
        print(exc.detailed_message())
        raise

However, not every failure is represented by an API exception.

Individual staging results may contain an ``error`` object. Similarly,
upload processing and import processing can fail asynchronously,
in which case the error is reported through the corresponding
``UploadModel``.

Requests to S3 are made independently of the SDK, so network errors
during the actual file transfer are handled through the ``requests``
exception hierarchy.

Make sure your application handles all of these failure scenarios.


Important considerations
------------------------

* Keep track of upload IDs, batch IDs, and import IDs. They identify
  different resources and are not interchangeable.
* Use the original file bytes to calculate checksums and construct
  multipart requests. Changing the contents after staging can cause
  integrity verification to fail.
* Keep signed S3 authorization fields confidential.
* Do not forward your Lokalise API token to the storage endpoint.
* Use explicit HTTP timeouts and bounded polling loops.
* Wait for upload processing to finish before starting an import.
* Handle individual file failures even when the API request itself
  succeeds.
* Files are imported as source content in the project's base language.
  The detected locale does not override the project's base language.
* Do not confuse successful import processing with completed
  translation.

Once translation is complete, you can export the translated content
from the project. See :doc:`exports` for more information.