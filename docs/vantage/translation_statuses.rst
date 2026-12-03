Translation statuses endpoint
=============================

.. py:currentmodule:: lokalise.client_vantage
  
`Translation status documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-translation-statuses-importid>`_.

Fetch translation status
------------------------

.. py:function:: translation_status(project_id: str, import_id: str)

  :param str project_id: ID of the project.
  :param str import_id: ID of the import.
  :return: Translation status model.

Example:

.. code-block:: python

  result = client.translation_status("project-id", "import-id")
  result.status

  for language in result.languages or []:
      print(language["locale"], language["status"])

Use this method to monitor translation progress after importing files.
A language with the ``COMPLETED`` status has finished translation,
including human review if required by the project.