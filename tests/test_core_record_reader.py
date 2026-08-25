from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader


class FakeCursor:
    def __init__(self, row):
        self.row = row
        self.execute_calls = []
        self.closed = False

    def execute(self, query, params):
        self.execute_calls.append((query, params))

    def fetchone(self):
        return self.row

    def close(self):
        self.closed = True


class FakePostgresConnection:
    def __init__(self, row):
        self.cursor_instance = FakeCursor(row)

    def cursor(self):
        return self.cursor_instance


def valid_row():
    return {
        "id": "00000000-0000-0000-0000-000000000001",
        "schema_version": "1.1.0",
        "previous_version_id": None,
        "system_status": "active",
        "type": "observation",
        "source": "synthetic",
        "source_id": "synthetic:source-1",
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


def test_missing_record_returns_none():
    connection = FakePostgresConnection(None)

    assert CoreRecordReader(connection).get_by_source_id("missing") is None


def test_invalid_persisted_contract_raises_validation_error_without_fallback():
    row = valid_row()
    row["content"] = {"raw_text": "missing normalized text"}
    connection = FakePostgresConnection(row)

    with pytest.raises(ValidationError):
        CoreRecordReader(connection).get_by_id(row["id"])
