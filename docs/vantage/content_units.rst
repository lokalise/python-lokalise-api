Content units endpoint
======================

.. py:currentmodule:: lokalise.client_vantage
  
`Content units documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-items-itemid-content-units-1>`_.

Fetch content units
-------------------

.. py:function:: content_units(project_id: str, item_id: str, params=None)

  :param str project_id: ID of the project.
  :param str item_id: ID of the item to fetch content units for.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of content units.

Example:

.. code-block:: python

  units = client.content_units("project-id", "item-id", params={"limit": 10})
  units[0].key  # => "welcome.title"
  units[0].source_segments_count  # => 1

  units.cursor
  units.has_next_page()