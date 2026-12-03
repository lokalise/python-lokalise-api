Project languages endpoint
==========================

.. py:currentmodule:: lokalise.client_vantage
  
`Project languages documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-languages>`_.

Fetch project languages
-----------------------

.. py:function:: project_languages(project_id: str)

  :param str project_id: ID of the project.
  :return: Collection of project languages.

Example:

.. code-block:: python

  languages = client.project_languages("project-id")
  languages[0].locale
  languages[0].language_id

The returned collection includes both the base language and all target
languages. This endpoint does not use pagination.