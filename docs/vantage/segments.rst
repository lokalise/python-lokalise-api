Segments endpoint
=================

.. py:currentmodule:: lokalise.client_vantage
  
`List segments documentation <https://developers.lokalise.com/reference/get_v1-projects-projectid-content-units-contentunitid-segments-1>`_.

`Update segment documentation <https://developers.lokalise.com/reference/patch_v1-projects-projectid-segments-segmentid>`_.

Fetch segments
--------------

.. py:function:: segments(project_id: str, content_unit_id: str, params=None)

  :param str project_id: ID of the project.
  :param str content_unit_id: ID of the content unit.
  :param dict params: (optional) Filtering and pagination parameters.
  :return: Collection of segments.

Example:

.. code-block:: python

  segments = client.segments("project-id", "content-unit-id")
  segments[0].value
  segments[0].status


Update a segment
----------------

.. py:function:: update_segment(project_id: str, segment_id: str, params: dict)

  :param str project_id: ID of the project.
  :param str segment_id: ID of the segment to update.
  :param dict params: Segment attributes to update.
  :return: Segment model.

Example:

.. code-block:: python

  segment = client.update_segment(
      "project-id",
      "segment-id",
      {"value": "Updated translation", "status": "APPROVED"},
  )

  segment.value
  segment.status
  segment.warnings