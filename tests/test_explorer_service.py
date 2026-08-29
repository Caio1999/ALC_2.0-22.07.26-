import base64
import json
from datetime import datetime, timedelta, timezone

import pytest

from src.explorer.service import BrowseRequest, ExplorerReadService
from src.query.core_record_reader import RecordCursor, RecordPage


class FakeReader:
    def __init__(self, page=None, error=None):
        self.page = page or RecordPage(records=[], next_cursor=None)
        self.error = error
        self.calls = []

    def count_records(self):
        return 3

    def count_by_source(self):
        return [("chatgpt", 2), ("daylio", 1)]

    def get_time_bounds(self):
        return (datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 2, 1, tzinfo=timezone.utc))

    def list_records(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return self.page


def test_overview_composes_factual_reader_results_and_empty_core():
    overview = ExplorerReadService(FakeReader()).get_overview()
    assert overview.total_records == 3
    assert [(item.source, item.count) for item in overview.source_counts] == [("chatgpt", 2), ("daylio", 1)]
    assert overview.earliest_timestamp == datetime(2026, 1, 1, tzinfo=timezone.utc)

    empty = FakeReader()
    empty.count_records = lambda: 0
    empty.count_by_source = lambda: []
    empty.get_time_bounds = lambda: (None, None)
    assert ExplorerReadService(empty).get_overview().source_counts == ()


def test_browse_forwards_factual_filters_and_cursor_round_trips():
    timestamp = datetime(2026, 1, 2, 10, 30, tzinfo=timezone(timedelta(hours=-3)))
    next_cursor = RecordCursor(timestamp, "exact-id")
    reader = FakeReader(RecordPage(records=[], next_cursor=next_cursor))
    service = ExplorerReadService(reader)
    request = BrowseRequest(source="daylio", start=timestamp, end=timestamp + timedelta(days=1), text="literal", page_size=7)
    response = service.browse_records(request)
    assert response.next_cursor is not None
    assert service._decode_cursor(response.next_cursor) == next_cursor
    assert reader.calls == [{"source": "daylio", "start": timestamp, "end": timestamp + timedelta(days=1), "text": "literal", "page_size": 7, "cursor": None}]

    service.browse_records(BrowseRequest(cursor=response.next_cursor))
    assert reader.calls[-1]["cursor"] == next_cursor


def test_cursor_rejects_invalid_base64_json_version_shape_timestamp_and_id():
    service = ExplorerReadService(FakeReader())
    with pytest.raises(ValueError, match="base64"):
        service._decode_cursor("%%%");
    invalid_json = base64.urlsafe_b64encode(b"no-json").decode().rstrip("=")
    with pytest.raises(ValueError, match="JSON"):
        service._decode_cursor(invalid_json)
    for payload, message in [
        ({"v": 2, "timestamp": "2026-01-01T00:00:00+00:00", "id": "x"}, "version"),
        ({"v": 1, "timestamp": "2026-01-01T00:00:00", "id": "x"}, "timezone"),
        ({"v": 1, "timestamp": "2026-01-01T00:00:00+00:00", "id": ""}, "non-empty"),
        ({"v": 1, "timestamp": "2026-01-01T00:00:00+00:00", "id": 1}, "non-empty"),
        ({"v": 1, "timestamp": "2026-01-01T00:00:00+00:00"}, "structure"),
    ]:
        token = base64.urlsafe_b64encode(json.dumps(payload).encode()).decode().rstrip("=")
        with pytest.raises(ValueError, match=message):
            service._decode_cursor(token)


def test_reader_error_propagates_without_fallback():
    with pytest.raises(RuntimeError, match="reader failed"):
        ExplorerReadService(FakeReader(error=RuntimeError("reader failed"))).browse_records(BrowseRequest())
