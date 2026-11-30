import hashlib
from datetime import datetime, timezone

import pytest

from src.query.graph_record_reader import GraphRecordReader


def _row(record_id: str):
    timestamp = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return (
        record_id, "4.0", None, "active", "note", "daylio",
        f"alc:v1:{hashlib.sha256(f'graph:{record_id}'.encode()).hexdigest()}",
        None, "c" * 64, "a" * 64, "b" * 64, None, timestamp,
        {"raw_text": "synthetic", "normalized_text": "synthetic"}, [], [], [],
        {"origin_system": "daylio", "ingestion_method": "test", "ingestion_timestamp": timestamp.isoformat(), "parser_version": "1.0"},
        1.0, 1,
    )


class _Cursor:
    def __init__(self, rows):
        self.rows = rows
        self.current = []

    def execute(self, sql, params=()):
        self.current = [self.rows[params[0]]] if params[0] in self.rows else []

    def fetchone(self):
        return self.current[0] if self.current else None

    def close(self):
        pass


class _Postgres:
    def __init__(self, rows):
        self.rows = rows

    def cursor(self):
        return _Cursor(self.rows)


class _Transaction:
    def __init__(self, rows):
        self.rows = rows
        self.query = None
        self.parameters = None

    def run(self, query, **parameters):
        self.query = query
        self.parameters = parameters
        return [{"core_record_id": value} for value in self.rows]


class _Session:
    def __init__(self, rows):
        self.rows = rows
        self.transaction = _Transaction(rows)
        self.used_execute_read = False
        self.closed = False

    def execute_read(self, callback):
        self.used_execute_read = True
        return callback(self.transaction)

    def close(self):
        self.closed = True


class _Driver:
    def __init__(self, rows):
        self.rows = rows
        self.default_access_mode = None
        self.session_instance = None

    def session(self, *, default_access_mode):
        self.default_access_mode = default_access_mode
        self.session_instance = _Session(self.rows)
        return self.session_instance


def test_graph_reader_enforces_read_only_parameterized_entity_query_and_filters_orphans():
    driver = _Driver(["record-a", "orphan-node"])
    reader = GraphRecordReader(driver, _Postgres({"record-a": _row("record-a")}))

    result = reader.search_by_entity("synthetic entity", limit=10)

    assert result.records[0].id == "record-a"
    assert result.graph_record_ids == ["record-a", "orphan-node"]
    assert result.orphan_records_filtered == 1
    assert driver.default_access_mode is not None
    assert driver.session_instance.used_execute_read is True
    assert driver.session_instance.closed is True
    assert "$entity_name" in driver.session_instance.transaction.query
    assert "synthetic entity" not in driver.session_instance.transaction.query
    assert driver.session_instance.transaction.parameters["entity_name"] == "synthetic entity"


def test_graph_reader_relation_query_uses_parameters_and_composes_filters():
    driver = _Driver(["record-a"])
    reader = GraphRecordReader(driver, _Postgres({"record-a": _row("record-a")}))
    start = datetime(2024, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 1, 1, tzinfo=timezone.utc)

    result = reader.search_by_relation("relates_to", source="daylio", start=start, end=end)

    assert result.orphan_records_filtered == 0
    tx = driver.session_instance.transaction
    assert "$relation_type" in tx.query
    assert "RELATES_TO" not in tx.query
    assert tx.parameters == {
        "relation_type": "RELATES_TO", "source": "daylio",
        "start": start.isoformat(), "end": end.isoformat(), "limit": 10,
    }


def test_graph_reader_fails_closed_without_execute_read():
    class _UnsafeSession:
        def close(self):
            pass

    class _UnsafeDriver:
        def session(self, **kwargs):
            return _UnsafeSession()

    reader = GraphRecordReader(_UnsafeDriver(), _Postgres({}))
    with pytest.raises(RuntimeError, match="execute_read"):
        reader.search_by_entity("entity")
