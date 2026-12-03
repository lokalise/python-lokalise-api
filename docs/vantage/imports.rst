Imports endpoint
================

.. py:currentmodule:: lokalise.client_vantage
  
`Imports documentation <https://developers.lokalise.com/reference/post_v1-projects-projectid-imports>`_.

Create an import
----------------

.. py:function:: create_import(project_id: str, params: dict)

  :param str project_id: ID of the project.
  :param dict params: Import parameters.
  :return: Import model.

Example:

.. code-block:: python

  result = client.create_import(
      "project-id",
      {"batchId": "batch-id"},
  )

  result.import_id

The import runs asynchronously. Use ``uploads()`` to monitor
the import progress and ``translation_status()`` to check
the translation status.