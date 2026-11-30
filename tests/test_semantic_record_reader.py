from dataclasses import FrozenInstanceError
from types import SimpleNamespace

import numpy as np
import pytest

from src.core.schema_models import CoreRecord
from src.query import semantic_record_reader
from src.query.semantic_record_reader import (
    CANONICAL_EMBEDDING_SPEC_ID,
    COMPATIBLE_EMBEDDING_SPEC_IDS,
    LINUX_RUNTIME_EMBEDDING_SPEC_ID,
    SemanticRecordReader,
    SemanticSearchHit,
)


class FakeCursor:
    def __init__(self, rows=()):
        self.rows = list(rows)
        self.execute_calls = []
        self.closed = False
        self.connection = None

    def execute(self, query, params):
        if self.connection is None or not self.connection.readonly:
            raise AssertionError("SQL ran before read-only session enforcement")
        self.connection.events.append("execute")
        self.execute_calls.append((query, params))

    def fetchall(self):
        return self.rows

    def close(self):
        self.closed = True


class FakeConnection:
    def __init__(self, cursor, *, set_session_error=None):
        self.cursor_instance = cursor
        self.cursor_instance.connection = self
        self.set_session_error = set_session_error
        self.set_session_calls = []
        self.commit_calls = 0
        self.rollback_calls = 0
        self.events = []
        self.readonly = False

    def set_session(self, *, readonly):
        self.events.append("set_session")
        self.set_session_calls.append(readonly)
        if self.set_session_error is not None:
            raise self.set_session_error
        self.readonly = readonly

    def cursor(self):
        return self.cursor_instance

    def commit(self):
        self.commit_calls += 1

    def rollback(self):
        self.rollback_calls += 1


class FakeEncoder:
    def __init__(self, spec_id=CANONICAL_EMBEDDING_SPEC_ID):
        self.spec_id = spec_id
        self.queries = []
        self.passage_calls = 0

    def build_spec(self):
        return SimpleNamespace(embedding_spec_id=self.spec_id)

    def encode_query(self, query):
        self.queries.append(query)
        return np.array([0.1, 0.2], dtype=np.float32)

    def encode_passages(self, passages):
        self.passage_calls += 1
        raise AssertionError("semantic reader must not encode passages")


@pytest.fixture
def factual_record():
    return CoreRecord.model_validate(
        {
            "id": "00000000-0000-0000-0000-000000000001",
            "schema_version": "1.1.0",
            "system_status": "active",
            "type": "observation",
            "source": "synthetic",
            "source_id": "fixture:record-1",
            "timestamp": "2026-01-01T00:00:00Z",
            "content": {"raw_text": "synthetic", "normalized_text": "synthetic"},
            "confidence": 1.0,
            "provenance": {
                "origin_system": "synthetic",
                "origin_file": "synthetic.json",
                "ingestion_method": "unit-test",
                "ingestion_timestamp": "2026-01-01T00:00:00Z",
                "parser_version": "test",
            },
        }
    )


def install_factual_reader(monkeypatch, records):
    class FakeCoreRecordReader:
        instances = []

        def __init__(self, connection):
            self.connection = connection
            self.requested_ids = []
            self.__class__.instances.append(self)

        def get_by_id(self, record_id):
            self.requested_ids.append(record_id)
            return records.get(record_id)

    monkeypatch.setattr(semantic_record_reader, "CoreRecordReader", FakeCoreRecordReader)
    return FakeCoreRecordReader


def make_reader(monkeypatch, *, rows=(), records=None, spec_id=CANONICAL_EMBEDDING_SPEC_ID):
    cursor = FakeCursor(rows)
    connection = FakeConnection(cursor)
    reader_class = install_factual_reader(monkeypatch, records or {})
    return SemanticRecordReader(connection, FakeEncoder(spec_id)), cursor, reader_class


@pytest.mark.parametrize("query", ["", "   ", "\t\n"])
def test_search_rejects_empty_or_whitespace_query(monkeypatch, query):
    reader, _, _ = make_reader(monkeypatch)
    with pytest.raises(ValueError, match="empty"):
        reader.search(query)


@pytest.mark.parametrize("query", [None, 1, [], {}])
def test_search_rejects_non_string_query(monkeypatch, query):
    reader, _, _ = make_reader(monkeypatch)
    with pytest.raises(TypeError, match="string"):
        reader.search(query)


@pytest.mark.parametrize("limit", [0, 101])
def test_search_rejects_limit_outside_range(monkeypatch, limit):
    reader, _, _ = make_reader(monkeypatch)
    with pytest.raises(ValueError, match="between"):
        reader.search("query", limit)


@pytest.mark.parametrize("limit", [True, False, 1.0, "1", None])
def test_search_rejects_non_integer_or_boolean_limit(monkeypatch, limit):
    reader, _, _ = make_reader(monkeypatch)
    with pytest.raises(TypeError, match="integer"):
        reader.search("query", limit)


@pytest.mark.parametrize("limit", [1, 100])
def test_search_accepts_limit_boundaries(monkeypatch, limit):
    reader, cursor, _ = make_reader(monkeypatch)
    assert reader.search("query", limit) == []
    assert cursor.execute_calls[0][1][-1] == limit


def test_search_defaults_to_ten_and_uses_query_encoding_and_pgvector(monkeypatch):
    reader, cursor, _ = make_reader(monkeypatch)
    assert reader.search("  lookup  ") == []
    query, params = cursor.execute_calls[0]
    assert reader.postgres_connection.set_session_calls == [True]
    assert reader.postgres_connection.events == ["set_session", "execute"]
    assert reader.postgres_connection.commit_calls == 0
    assert reader.postgres_connection.rollback_calls == 0
    assert reader.encoder.queries == ["lookup"]
    assert reader.encoder.passage_calls == 0
    assert params == ("[0.100000001,0.200000003]", list(COMPATIBLE_EMBEDDING_SPEC_IDS), 10)
    assert "embedding <=> %s::vector" in query
    assert "embedding_spec_id = ANY(%s)" in query
    assert "MATERIALIZED" in query
    assert "LIMIT %s" in query
    assert cursor.closed is True
    assert not any(keyword in query.upper() for keyword in ("INSERT", "UPDATE", "DELETE"))


def test_search_is_strictly_canonical_and_fails_closed_before_encoding_or_sql(monkeypatch):
    reader, cursor, _ = make_reader(monkeypatch, spec_id="a" * 64)
    with pytest.raises(ValueError, match="canonical"):
        reader.search("query")
    assert reader.encoder.queries == []
    assert cursor.execute_calls == []


def test_constructor_fails_closed_when_read_only_session_enforcement_fails(monkeypatch):
    cursor = FakeCursor()
    connection = FakeConnection(cursor, set_session_error=RuntimeError("active transaction"))
    encoder = FakeEncoder()
    install_factual_reader(monkeypatch, {})

    with pytest.raises(RuntimeError, match="read-only PostgreSQL session"):
        SemanticRecordReader(connection, encoder)

    assert connection.set_session_calls == [True]
    assert connection.events == ["set_session"]
    assert cursor.execute_calls == []
    assert encoder.queries == []
    assert connection.commit_calls == 0
    assert connection.rollback_calls == 0


def test_search_materializes_auditable_hits_uses_factual_reader_and_caches_records(
    monkeypatch, factual_record
):
    rows = [
        (factual_record.id, CANONICAL_EMBEDDING_SPEC_ID, 0, 0, 12, 0.25),
        (factual_record.id, CANONICAL_EMBEDDING_SPEC_ID, 1, 8, 20, 0.5),
    ]
    reader, _, reader_class = make_reader(
        monkeypatch, rows=rows, records={factual_record.id: factual_record}
    )
    hits = reader.search("query")
    assert all(isinstance(hit, SemanticSearchHit) for hit in hits)
    assert hits[0].core_record is factual_record
    assert hits[0].cosine_similarity == 1.0 - hits[0].cosine_distance
    assert [(hit.chunk_index, hit.token_start, hit.token_end) for hit in hits] == [
        (0, 0, 12),
        (1, 8, 20),
    ]
    assert reader_class.instances[0].connection is reader.postgres_connection
    assert reader_class.instances[0].connection.readonly is True
    assert reader_class.instances[0].requested_ids == [factual_record.id]
    assert "embedding" not in SemanticSearchHit.__dataclass_fields__
    with pytest.raises(FrozenInstanceError):
        hits[0].chunk_index = 9


def test_search_fails_closed_when_a_ranked_embedding_has_no_core_record(monkeypatch):
    record_id = "00000000-0000-0000-0000-000000000009"
    reader, _, _ = make_reader(
        monkeypatch,
        rows=[(record_id, CANONICAL_EMBEDDING_SPEC_ID, 0, 0, 1, 0.1)],
    )
    with pytest.raises(ValueError, match="missing CoreRecord"):
        reader.search("query")


def test_search_fails_closed_when_factual_record_id_differs_from_semantic_hit(
    monkeypatch, factual_record
):
    semantic_record_id = "00000000-0000-0000-0000-000000000009"
    reader, _, _ = make_reader(
        monkeypatch,
        rows=[(semantic_record_id, CANONICAL_EMBEDDING_SPEC_ID, 0, 0, 1, 0.1)],
        records={semantic_record_id: factual_record},
    )
    with pytest.raises(ValueError, match="mismatched record id"):
        reader.search("query")


def test_ranked_rows_preserve_distance_ties_by_core_record_and_chunk(monkeypatch, factual_record):
    first_id = "00000000-0000-0000-0000-000000000001"
    second_id = "00000000-0000-0000-0000-000000000002"
    second_record = factual_record.model_copy(update={"id": second_id})
    rows = [
        (first_id, CANONICAL_EMBEDDING_SPEC_ID, 0, 0, 1, 0.25),
        (first_id, CANONICAL_EMBEDDING_SPEC_ID, 1, 1, 2, 0.25),
        (second_id, CANONICAL_EMBEDDING_SPEC_ID, 0, 0, 1, 0.25),
    ]
    reader, _, _ = make_reader(
        monkeypatch, rows=rows, records={first_id: factual_record, second_id: second_record}
    )
    hits = reader.search("query")
    assert [(hit.core_record_id, hit.chunk_index) for hit in hits] == [
        (first_id, 0),
        (first_id, 1),
        (second_id, 0),
    ]


def test_sql_declares_deterministic_distance_id_and_chunk_tie_breaking(monkeypatch):
    reader, cursor, _ = make_reader(monkeypatch)
    reader.search("query")
    query = " ".join(cursor.execute_calls[0][0].split())
    assert "ORDER BY cosine_distance ASC, core_record_id ASC, chunk_index ASC" in query


def test_search_accepts_linux_runtime_compatible_spec(monkeypatch, factual_record):
    rows = [(factual_record.id, LINUX_RUNTIME_EMBEDDING_SPEC_ID, 0, 0, 12, 0.15)]
    reader, cursor, _ = make_reader(
        monkeypatch,
        rows=rows,
        records={factual_record.id: factual_record},
        spec_id=LINUX_RUNTIME_EMBEDDING_SPEC_ID,
    )
    hits = reader.search("lookup", limit=5)
    assert len(hits) == 1
    assert hits[0].embedding_spec_id == LINUX_RUNTIME_EMBEDDING_SPEC_ID
    assert cursor.execute_calls[-1][1][1] == list(COMPATIBLE_EMBEDDING_SPEC_IDS)
