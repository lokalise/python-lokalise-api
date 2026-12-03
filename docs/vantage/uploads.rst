Uploads endpoint
================

.. py:currentmodule:: lokalise.client_vantage
  
`List uploads documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-uploads>`_.

`Stage uploads documentation <https://developers.lokalise.com/reference/post_v1-projects-projectid-uploads>`_.

`Complete uploads documentation <https://developers.lokalise.com/reference/post_v1-projects-projectid-uploads-actions-complete>`_.

Fetch uploads
-------------

.. py:function:: uploads(project_id: str, params=None)

  :param str project_id: ID of the project.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of uploads.

Example:

.. code-block:: python

  uploads = client.uploads("project-id")
  uploads[0].upload_id
  uploads[0].file_name
  uploads[0].status

Stage uploads
-------------

.. py:function:: stage_uploads(project_id: str, params: dict)

  :param str project_id: ID of the project.
  :param dict params: Files to register for uploading.
  :return: Upload batch model.

Example:

.. code-block:: python

  import hashlib

  content = b"# Hello world\n"

  batch = client.stage_uploads(
      "project-id",
      {
          "uploads": [
              {
                  "fileName": "example.md",
                  "mimeType": "text/markdown",
                  "size": len(content),
                  "checksum": hashlib.md5(
                      content, usedforsecurity=False
                  ).hexdigest(),
              },
          ],
      },
  )

  batch.batch_id
  batch.uploads

This method registers files but does not upload their contents.
Use the returned upload targets to send the files directly to S3
using an HTTP client.

Complete uploads
----------------

.. py:function:: complete_uploads(project_id: str, params: dict)

  :param str project_id: ID of the project.
  :param dict params: Batch or individual uploads to complete.
  :return: None.

Example:

.. code-block:: python

  client.complete_uploads(
      "project-id",
      {"batchId": batch.batch_id},
  )

Call this method only after uploading the file contents to S3.
Use ``uploads()`` to monitor file processing before importing
the files into the project.