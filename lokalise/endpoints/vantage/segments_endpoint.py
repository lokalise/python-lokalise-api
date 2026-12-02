"""
lokalise.endpoints.vantage.segments_endpoint
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Module containing the Vantage segments endpoint.
"""

from lokalise.endpoints.vantage.base_endpoint import BaseVantageEndpoint


class SegmentsEndpoint(BaseVantageEndpoint):
    """Describes the Vantage segments endpoint."""

    PATH = "projects/$project_id/content-units/$content_unit_id/segments"
    UPDATE_PATH = "projects/$project_id/segments/$segment_id"
