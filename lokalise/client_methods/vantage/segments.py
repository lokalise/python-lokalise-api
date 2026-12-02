"""
lokalise.client_methods.vantage.segments
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Vantage API client methods for segments.
"""

from typing import Any

from lokalise.collections.vantage.segments import SegmentsCollection
from lokalise.mixins.endpoint_provider import EndpointProviderMixin
from lokalise.models.vantage.segment import SegmentModel


class SegmentMethods(EndpointProviderMixin):
    """Vantage segment client methods."""

    def segments(
        self,
        project_id: str,
        content_unit_id: str,
        params: dict[str, Any] | None = None,
    ) -> SegmentsCollection:
        """List segments of a content unit."""
        response = self.vantage_endpoint("segments").all(
            params=params,
            project_id=project_id,
            content_unit_id=content_unit_id,
        )

        return SegmentsCollection(response)

    def update_segment(
        self,
        project_id: str,
        segment_id: str,
        params: dict[str, Any],
    ) -> SegmentModel:
        """Update a segment."""
        response = self.vantage_endpoint("segments").update(
            params=params,
            project_id=project_id,
            segment_id=segment_id,
        )

        return SegmentModel.from_response(response)
