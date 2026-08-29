from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader, RecordCursor


class FakeCursor:
    def __init__(self, row=None, rows=None, fetchall_error=None):
        self.row = row
        self.rows = rows if rows is not None else ([] if row is None else [row])
        self.fetchall_error = fetchall_error
        self.execute_calls = []
        self.closed = False

    def execute(self, query, params):
        self.execute_calls.append((query, params))

    def fetchone(self):
        return self.row

    def fetchall(self):
        if self.fetchall_error is not None:
            raise self.fetchall_error
        return self.rows

    def close(self):
        self.closed = True


class FakePostgresConnection:
    def __init__(self, row=None, rows=None, fetchall_error=None):
        self.cursor_instance = FakeCursor(row, rows, fetchall_error)

    def cursor(self):
        return self.cursor_instance


class SequentialPostgresConnection:
    def __init__(self, cursors):
        self.cursors = list(cursors)

    def cursor(self):
        if not self.cursors:
            raise AssertionError("unexpected cursor request")
        return self.cursors.pop(0)


def valid_row():
    return {
        "id": "00000000-0000-0000-0000-000000000001",
        "schema_version": "1.1.0",
        "previous_version_id": None,
        "system_status": "active",
        "type": "observation",
        "source": "synthetic",
        "source_id": "synthetic:source-1",
        "source_item_id": None,
        "source_occurrence_key": None,
        "source_state_sha256": None,
        "record_state_sha256": None,
        "version_reason": None,
        "timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
        "content": {"raw_text": "raw evidence", "normalized_text": "raw evidence"},
        "entities": [],
        "events": [],
        "relations": [],
        "provenance": {
            "origin_system": "synthetic",
            "origin_file": "raw/synthetic/source.json",
            "ingestion_method": "unit_test",
            "ingestion_timestamp": datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc),
            "parser_version": "test",
        },
        "confidence": 1.0,
        "version": 1,
    }


def valid_v4_row():
    row = valid_row()
    row.update(
        source_id=f"alc:v1:{'a' * 64}",
        source_item_id="item-1",
        source_state_sha256="b" * 64,
        record_state_sha256="c" * 64,
    )
    return row


def test_get_by_source_id_reconstructs_core_record_and_uses_parameters():
    connection = FakePostgresConnection(valid_row())
    reader = CoreRecordReader(connection)

    record = reader.get_by_source_id("synthetic:source-1")

    assert isinstance(record, CoreRecord)
    assert record.id == "00000000-0000-0000-0000-000000000001"
    assert record.source == "synthetic"
    assert record.source_id == "synthetic:source-1"
    assert record.timestamp == datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    assert record.content.raw_text == "raw evidence"
    assert record.content.normalized_text == "raw evidence"
    assert record.provenance.origin_file == "raw/synthetic/source.json"

    query, params = connection.cursor_instance.execute_calls[0]
    assert "WHERE source_id = %s" in query
    assert params == ("synthetic:source-1",)
    assert "synthetic:source-1" not in query
    assert connection.cursor_instance.closed is True


def test_get_by_id_reconstructs_the_same_contract_and_uses_parameters():
    connection = FakePostgresConnection(valid_row())
    reader = CoreRecordReader(connection)

    record = reader.get_by_id("00000000-0000-0000-0000-000000000001")

    assert isinstance(record, CoreRecord)
    assert record.model_dump(mode="json") == CoreRecord.model_validate(valid_row()).model_dump(
        mode="json"
    )

    query, params = connection.cursor_instance.execute_calls[0]
    assert "WHERE id = %s" in query
    assert params == ("00000000-0000-0000-0000-000000000001",)
    assert "00000000-0000-0000-0000-000000000001" not in query


def test_reader_round_trip_v4_includes_all_v4_columns():
    row = valid_v4_row()
    connection = FakePostgresConnection(row)

    record = CoreRecordReader(connection).get_by_id(row["id"])

    assert record is not None
    assert record.source_item_id == "item-1"
    assert record.source_occurrence_key is None
    assert record.source_state_sha256 == "b" * 64
    assert record.record_state_sha256 == "c" * 64
    assert record.version_reason is None
    query, _ = connection.cursor_instance.execute_calls[0]
    for column in (
        "source_item_id",
        "source_occurrence_key",
        "source_state_sha256",
        "record_state_sha256",
        "version_reason",
    ):
        assert column in query


def test_reader_legacy_row_keeps_v4_fields_null():
    record = CoreRecordReader(FakePostgresConnection(valid_row())).get_by_source_id(
        "synthetic:source-1"
    )

    assert record is not None
    assert record.source_item_id is None
    assert record.source_occurrence_key is None
    assert record.source_state_sha256 is None
    assert record.record_state_sha256 is None
    assert record.version_reason is None


def test_reader_tuple_round_trip_preserves_v4_column_order():
    row = valid_v4_row()
    tuple_row = tuple(row[column] for column in CoreRecordReader._COLUMNS)

    record = CoreRecordReader(FakePostgresConnection(tuple_row)).get_by_id(row["id"])

    assert record is not None
    assert record.model_dump(mode="json") == CoreRecord.model_validate(row).model_dump(
        mode="json"
    )


def test_missing_record_returns_none():
    connection = FakePostgresConnection(None)

    assert CoreRecordReader(connection).get_by_source_id("missing") is None


def test_invalid_persisted_contract_raises_validation_error_without_fallback():
    row = valid_row()
    row["content"] = {"raw_text": "missing normalized text"}
    connection = FakePostgresConnection(row)

    with pytest.raises(ValidationError):
        CoreRecordReader(connection).get_by_id(row["id"])


def test_get_by_time_reconstructs_records_with_parameterized_half_open_query_and_order():
    first = valid_row()
    first["id"] = "00000000-0000-0000-0000-000000000002"
    first["timestamp"] = datetime(2026, 1, 2, 12, 0, tzinfo=timezone.utc)
    second = valid_row()
    second["timestamp"] = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 3, tzinfo=timezone.utc)
    connection = FakePostgresConnection(rows=[first, second])

    records = CoreRecordReader(connection).get_by_time(start, end)

    assert isinstance(records, list)
    assert [record.id for record in records] == [first["id"], second["id"]]
    query, params = connection.cursor_instance.execute_calls[0]
    assert "timestamp >= %s AND timestamp < %s" in query
    assert "ORDER BY timestamp ASC, id ASC" in query
    assert params == (start, end)
    assert "2026-01-01" not in query
    assert connection.cursor_instance.closed is True


def test_get_by_time_empty_result_returns_empty_list_and_closes_cursor():
    connection = FakePostgresConnection(rows=[])

    assert CoreRecordReader(connection).get_by_time(
        datetime(2026, 1, 1, tzinfo=timezone.utc),
        datetime(2026, 1, 2, tzinfo=timezone.utc),
    ) == []
    assert connection.cursor_instance.closed is True


@pytest.mark.parametrize(
    "start,end",
    [
        (datetime(2026, 1, 1), datetime(2026, 1, 2, tzinfo=timezone.utc)),
        (datetime(2026, 1, 1, tzinfo=timezone.utc), datetime(2026, 1, 2)),
        (
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 1, tzinfo=timezone.utc),
        ),
        (
            datetime(2026, 1, 2, tzinfo=timezone.utc),
            datetime(2026, 1, 1, tzinfo=timezone.utc),
        ),
    ],
)
def test_get_by_time_rejects_invalid_bounds(start, end):
    with pytest.raises((TypeError, ValueError)):
        CoreRecordReader(FakePostgresConnection(rows=[])).get_by_time(start, end)


def test_get_by_time_rejects_invalid_persisted_contract_and_closes_cursor():
    row = valid_row()
    row["content"] = {"raw_text": "missing normalized text"}
    connection = FakePostgresConnection(rows=[row])

    with pytest.raises(ValidationError):
        CoreRecordReader(connection).get_by_time(
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 2, tzinfo=timezone.utc),
        )
    assert connection.cursor_instance.closed is True


def test_get_by_time_closes_cursor_when_query_fails():
    class QueryFailingCursor(FakeCursor):
        def execute(self, query, params):
            super().execute(query, params)
            raise RuntimeError("synthetic query failure")

    connection = FakePostgresConnection(rows=[])
    connection.cursor_instance = QueryFailingCursor(rows=[])

    with pytest.raises(RuntimeError, match="synthetic query failure"):
        CoreRecordReader(connection).get_by_time(
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 2, tzinfo=timezone.utc),
        )
    assert connection.cursor_instance.closed is True


def test_get_by_time_closes_cursor_when_fetch_fails():
    connection = FakePostgresConnection(
        rows=[], fetchall_error=RuntimeError("synthetic fetch failure")
    )

    with pytest.raises(RuntimeError, match="synthetic fetch failure"):
        CoreRecordReader(connection).get_by_time(
            datetime(2026, 1, 1, tzinfo=timezone.utc),
            datetime(2026, 1, 2, tzinfo=timezone.utc),
        )
    assert connection.cursor_instance.closed is True


def test_get_by_text_reconstructs_multiple_records_with_parameterized_literal_search():
    first = valid_row()
    first["id"] = "00000000-0000-0000-0000-000000000002"
    first["content"]["normalized_text"] = "alpha first"
    second = valid_row()
    second["id"] = "00000000-0000-0000-0000-000000000003"
    second["content"]["normalized_text"] = "alpha second"
    connection = FakePostgresConnection(rows=[first, second])

    records = CoreRecordReader(connection).get_by_text("  Alpha  ", limit=2)

    assert isinstance(records, list)
    assert all(isinstance(record, CoreRecord) for record in records)
    assert [record.id for record in records] == [first["id"], second["id"]]
    query, params = connection.cursor_instance.execute_calls[0]
    assert "content ->> 'normalized_text' ILIKE %s" in query
    assert "ESCAPE E'\\\\'" in query
    assert "ORDER BY timestamp ASC, id ASC" in query
    assert "LIMIT %s" in query
    assert params == ("%Alpha%", 2)
    assert "Alpha" not in query
    assert connection.cursor_instance.closed is True


def test_get_by_text_escapes_like_wildcards_and_preserves_semicolon_as_parameter():
    connection = FakePostgresConnection(rows=[])

    CoreRecordReader(connection).get_by_text(r"  100%_ready;\path  ")

    query, params = connection.cursor_instance.execute_calls[0]
    assert "100%_ready" not in query
    assert params == (r"%100\%\_ready;\\path%", 100)
    assert connection.cursor_instance.closed is True


def test_get_by_text_empty_result_returns_empty_list_and_closes_cursor():
    connection = FakePostgresConnection(rows=[])

    assert CoreRecordReader(connection).get_by_text("missing") == []
    assert connection.cursor_instance.closed is True


@pytest.mark.parametrize("query", [None, 1, [], {}])
def test_get_by_text_rejects_non_string_query(query):
    with pytest.raises(TypeError):
        CoreRecordReader(FakePostgresConnection(rows=[])).get_by_text(query)


@pytest.mark.parametrize("query", ["", "   ", "\t\n"])
def test_get_by_text_rejects_empty_query_after_stripping(query):
    with pytest.raises(ValueError):
        CoreRecordReader(FakePostgresConnection(rows=[])).get_by_text(query)


@pytest.mark.parametrize("limit", [True, False, 1.0, "1", None])
def test_get_by_text_rejects_non_integer_or_boolean_limit(limit):
    with pytest.raises(TypeError):
        CoreRecordReader(FakePostgresConnection(rows=[])).get_by_text("term", limit)


@pytest.mark.parametrize("limit", [0, -1, 101])
def test_get_by_text_rejects_limit_outside_allowed_range(limit):
    with pytest.raises(ValueError):
        CoreRecordReader(FakePostgresConnection(rows=[])).get_by_text("term", limit)


def test_get_by_text_rejects_invalid_persisted_contract_and_closes_cursor():
    row = valid_row()
    row["content"] = {"raw_text": "missing normalized text"}
    connection = FakePostgresConnection(rows=[row])

    with pytest.raises(ValidationError):
        CoreRecordReader(connection).get_by_text("term")
    assert connection.cursor_instance.closed is True


def test_get_by_text_closes_cursor_when_query_fails():
    class QueryFailingCursor(FakeCursor):
        def execute(self, query, params):
            super().execute(query, params)
            raise RuntimeError("synthetic query failure")

    connection = FakePostgresConnection(rows=[])
    connection.cursor_instance = QueryFailingCursor(rows=[])

    with pytest.raises(RuntimeError, match="synthetic query failure"):
        CoreRecordReader(connection).get_by_text("term")
    assert connection.cursor_instance.closed is True


def test_get_by_text_closes_cursor_when_fetch_fails():
    connection = FakePostgresConnection(
        rows=[], fetchall_error=RuntimeError("synthetic fetch failure")
    )

    with pytest.raises(RuntimeError, match="synthetic fetch failure"):
        CoreRecordReader(connection).get_by_text("term")
    assert connection.cursor_instance.closed is True


def test_count_records_is_parameterless_and_closes_cursor():
    connection = FakePostgresConnection(row=(3,))

    assert CoreRecordReader(connection).count_records() == 3

    query, params = connection.cursor_instance.execute_calls[0]
    assert query == "SELECT COUNT(*) FROM core_records"
    assert params == ()
    assert connection.cursor_instance.closed is True


def test_count_by_source_is_deterministic_and_closes_cursor():
    connection = FakePostgresConnection(rows=[("chatgpt", 2), ("daylio", 1)])

    assert CoreRecordReader(connection).count_by_source() == [("chatgpt", 2), ("daylio", 1)]

    query, params = connection.cursor_instance.execute_calls[0]
    assert "GROUP BY source" in query
    assert "ORDER BY source ASC" in query
    assert params == ()
    assert connection.cursor_instance.closed is True


def test_get_time_bounds_returns_aware_minimum_and_maximum_or_empty_bounds():
    earliest = datetime(2026, 1, 1, tzinfo=timezone.utc)
    latest = datetime(2026, 2, 1, tzinfo=timezone.utc)
    connection = FakePostgresConnection(row=(earliest, latest))

    assert CoreRecordReader(connection).get_time_bounds() == (earliest, latest)
    assert "MIN(timestamp), MAX(timestamp)" in connection.cursor_instance.execute_calls[0][0]
    assert connection.cursor_instance.closed is True

    empty_connection = FakePostgresConnection(row=(None, None))
    assert CoreRecordReader(empty_connection).get_time_bounds() == (None, None)
    assert empty_connection.cursor_instance.closed is True


def _record(number, timestamp, *, source="synthetic", normalized_text="alpha"):
    row = valid_v4_row()
    row["id"] = f"00000000-0000-0000-0000-{number:012d}"
    row["source"] = source
    row["timestamp"] = timestamp
    row["content"] = {"raw_text": normalized_text, "normalized_text": normalized_text}
    return row


def test_list_records_default_order_limit_and_next_cursor():
    newest = _record(3, datetime(2026, 1, 3, tzinfo=timezone.utc))
    middle = _record(2, datetime(2026, 1, 2, tzinfo=timezone.utc))
    oldest = _record(1, datetime(2026, 1, 1, tzinfo=timezone.utc))
    connection = FakePostgresConnection(rows=[newest, middle, oldest])

    page = CoreRecordReader(connection).list_records(page_size=2)

    assert [record.id for record in page.records] == [newest["id"], middle["id"]]
    assert page.next_cursor == RecordCursor(middle["timestamp"], middle["id"])
    query, params = connection.cursor_instance.execute_calls[0]
    assert "ORDER BY timestamp DESC, id DESC" in query
    assert "OFFSET" not in query
    assert "LIMIT %s" in query
    assert params == (3,)
    assert connection.cursor_instance.closed is True


def test_list_records_filters_combine_with_parameterized_literal_text_and_half_open_time():
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 2, 1, tzinfo=timezone.utc)
    connection = FakePostgresConnection(rows=[])

    page = CoreRecordReader(connection).list_records(
        source="  daylio ", start=start, end=end, text=r"  100%_ready;\path  ", page_size=7
    )

    assert page.records == []
    assert page.next_cursor is None
    query, params = connection.cursor_instance.execute_calls[0]
    assert "source = %s" in query
    assert "timestamp >= %s" in query
    assert "timestamp < %s" in query
    assert "content ->> 'normalized_text' ILIKE %s ESCAPE E'\\\\'" in query
    assert "daylio" not in query
    assert "100%_ready" not in query
    assert params == ("daylio", start, end, r"%100\%\_ready;\\path%", 8)
    assert connection.cursor_instance.closed is True


@pytest.mark.parametrize(
    "kwargs,expected_clause",
    [
        ({"source": "daylio"}, "source = %s"),
        ({"start": datetime(2026, 1, 1, tzinfo=timezone.utc)}, "timestamp >= %s"),
        ({"end": datetime(2026, 2, 1, tzinfo=timezone.utc)}, "timestamp < %s"),
        ({"text": "literal"}, "content ->> 'normalized_text' ILIKE %s"),
    ],
)
def test_list_records_applies_each_optional_filter_independently(kwargs, expected_clause):
    connection = FakePostgresConnection(rows=[])

    CoreRecordReader(connection).list_records(**kwargs)

    query, _ = connection.cursor_instance.execute_calls[0]
    assert expected_clause in query
    assert connection.cursor_instance.closed is True


@pytest.mark.parametrize(
    "kwargs",
    [
        {"source": "   "},
        {"source": 1},
        {"text": "   "},
        {"text": 1},
        {"page_size": True},
        {"page_size": 0},
        {"page_size": 101},
        {"start": datetime(2026, 1, 1)},
        {"end": datetime(2026, 1, 1)},
        {
            "start": datetime(2026, 1, 2, tzinfo=timezone.utc),
            "end": datetime(2026, 1, 1, tzinfo=timezone.utc),
        },
        {"cursor": RecordCursor(datetime(2026, 1, 1), "id")},
        {"cursor": RecordCursor(datetime(2026, 1, 1, tzinfo=timezone.utc), " ")},
        {"cursor": "not-a-cursor"},
    ],
)
def test_list_records_rejects_invalid_filters_bounds_page_size_and_cursor(kwargs):
    with pytest.raises((TypeError, ValueError)):
        CoreRecordReader(FakePostgresConnection(rows=[])).list_records(**kwargs)


def test_list_records_applies_keyset_cursor_and_closes_on_validation_failure():
    cursor = RecordCursor(datetime(2026, 1, 2, tzinfo=timezone.utc), "cursor-id")
    row = _record(1, datetime(2026, 1, 1, tzinfo=timezone.utc))
    connection = FakePostgresConnection(rows=[row])

    page = CoreRecordReader(connection).list_records(cursor=cursor)

    query, params = connection.cursor_instance.execute_calls[0]
    assert "(timestamp, id) < (%s, %s)" in query
    assert params == (cursor.timestamp, cursor.id, 51)
    assert page.next_cursor is None
    assert connection.cursor_instance.closed is True

    invalid = _record(2, datetime(2026, 1, 2, tzinfo=timezone.utc))
    invalid["content"] = {"raw_text": "missing normalized text"}
    failing_connection = FakePostgresConnection(rows=[invalid])
    with pytest.raises(ValidationError):
        CoreRecordReader(failing_connection).list_records()
    assert failing_connection.cursor_instance.closed is True


def test_list_records_closes_cursor_on_query_and_fetch_failure():
    class QueryFailingCursor(FakeCursor):
        def execute(self, query, params):
            super().execute(query, params)
            raise RuntimeError("synthetic query failure")

    query_connection = FakePostgresConnection(rows=[])
    query_connection.cursor_instance = QueryFailingCursor(rows=[])
    with pytest.raises(RuntimeError, match="synthetic query failure"):
        CoreRecordReader(query_connection).list_records()
    assert query_connection.cursor_instance.closed is True

    fetch_connection = FakePostgresConnection(
        rows=[], fetchall_error=RuntimeError("synthetic fetch failure")
    )
    with pytest.raises(RuntimeError, match="synthetic fetch failure"):
        CoreRecordReader(fetch_connection).list_records()
    assert fetch_connection.cursor_instance.closed is True


def test_get_lineage_returns_standalone_and_missing_record_without_inference():
    standalone = valid_v4_row()
    standalone["source_item_id"] = None
    standalone["source_occurrence_key"] = "d" * 64
    standalone["previous_version_id"] = None
    standalone["version"] = 1
    standalone["version_reason"] = None
    lookup_cursor = FakeCursor(row=standalone)
    children_cursor = FakeCursor(rows=[])
    connection = SequentialPostgresConnection([lookup_cursor, children_cursor])

    assert CoreRecordReader(connection).get_lineage(standalone["id"]) == [
        CoreRecord.model_validate(standalone)
    ]
    assert "previous_version_id = %s" in children_cursor.execute_calls[0][0]
    assert children_cursor.execute_calls[0][1] == (standalone["id"],)
    assert lookup_cursor.closed is True and children_cursor.closed is True

    assert CoreRecordReader(FakePostgresConnection(None)).get_lineage("missing") == []


def test_get_lineage_recovers_ancestors_and_descendants_from_the_middle():
    oldest = valid_v4_row()
    oldest["id"] = "00000000-0000-0000-0000-000000000011"
    oldest["version"] = 1
    oldest["previous_version_id"] = None
    oldest["version_reason"] = None
    middle = valid_v4_row()
    middle["id"] = "00000000-0000-0000-0000-000000000012"
    middle["version"] = 2
    middle["previous_version_id"] = oldest["id"]
    middle["version_reason"] = "SOURCE_CHANGE"
    newest = valid_v4_row()
    newest["id"] = "00000000-0000-0000-0000-000000000013"
    newest["version"] = 3
    newest["previous_version_id"] = middle["id"]
    newest["version_reason"] = "SOURCE_CHANGE"
    cursors = [
        FakeCursor(row=middle),
        FakeCursor(row=oldest),
        FakeCursor(rows=[newest]),
        FakeCursor(rows=[]),
    ]
    connection = SequentialPostgresConnection(cursors)

    lineage = CoreRecordReader(connection).get_lineage(middle["id"])

    assert [record.id for record in lineage] == [oldest["id"], middle["id"], newest["id"]]
    assert cursors[2].execute_calls[0][1] == (middle["id"],)
    assert cursors[3].execute_calls[0][1] == (newest["id"],)
    assert all(cursor.closed for cursor in cursors)


def test_get_lineage_detects_cycles_and_never_uses_identity_heuristics():
    first = valid_v4_row()
    first["id"] = "00000000-0000-0000-0000-000000000021"
    first["previous_version_id"] = "00000000-0000-0000-0000-000000000022"
    first["version"] = 2
    first["version_reason"] = "SOURCE_CHANGE"
    second = valid_v4_row()
    second["id"] = "00000000-0000-0000-0000-000000000022"
    second["previous_version_id"] = first["id"]
    second["version"] = 2
    second["version_reason"] = "SOURCE_CHANGE"
    cursors = [FakeCursor(row=first), FakeCursor(row=second), FakeCursor(row=first)]

    with pytest.raises(ValueError, match="cycle"):
        CoreRecordReader(SequentialPostgresConnection(cursors)).get_lineage(first["id"])

    queries = [call[0] for cursor in cursors for call in cursor.execute_calls]
    assert all("source_item_id" not in query.split("WHERE", 1)[-1] for query in queries)
    assert all("source_id" not in query.split("WHERE", 1)[-1] for query in queries)
