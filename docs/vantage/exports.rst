Exports endpoint
================

.. py:currentmodule:: lokalise.client_vantage
  
`List exports documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-exports>`_.

`Get an export documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-exports-exportid>`_.

`Create an export documentation <https://developers.lokalise.com/reference/post_v1-projects-projectid-exports>`_.

`Get a download URL documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-exports-exportid-download-url>`_.

Fetch exports
-------------

.. py:function:: exports(project_id: str, params=None)

  :param str project_id: ID of the project.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of exports.

Example:

.. code-block:: python

  exports = client.exports("project-id")
  exports[0].export_id
  exports[0].status

Fetch a single export
---------------------

.. py:function:: export(project_id: str, export_id: str)

  :param str project_id: ID of the project.
  :param str export_id: ID of the export.
  :return: Export model.

Example:

.. code-block:: python

  export = client.export("project-id", "export-id")
  export.status
  export.processed_items_count

Create an export
----------------

.. py:function:: create_export(project_id: str, params=None)

  :param str project_id: ID of the project.
  :param dict params: (optional) Export parameters.
  :return: Export model.

Example:

.. code-block:: python

  export = client.create_export(
      "project-id",
      {"locales": ["fr"]},
  )

  export.export_id
  export.status

Exports run asynchronously. Use ``export()`` to check the status
before requesting a download URL.

Fetch an export download URL
----------------------------

.. py:function:: export_download_url(project_id: str, export_id: str)

  :param str project_id: ID of the project.
  :param str export_id: ID of the completed export.
  :return: Export download URL model.

Example:

.. code-block:: python

  result = client.export_download_url("project-id", "export-id")
  result.download_url

The download URL is temporary and can only be requested for a
completed export.