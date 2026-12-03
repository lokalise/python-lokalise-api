Project items endpoint
======================

.. py:currentmodule:: lokalise.client_vantage
  
`Project items documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-items-1>`_.

Fetch project items
-------------------

.. py:function:: project_items(project_id: str, params=None)

  :param str project_id: ID of the project.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of project items.

Example:

.. code-block:: python

  items = client.project_items("project-id", params={"limit": 10})
  items[0].id
  items[0].name
  items[0].created_at