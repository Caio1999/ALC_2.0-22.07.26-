import hashlib
import hashlib as _hashlib


def _valid_sha256_source_id(seed: str) -> str:
    return _hashlib.sha256(seed.encode('utf-8')).hexdigest()

from datetime import datetime, timezone
import numpy as np

from src.query.query_engine import QueryEngine
from src.query.semantic_record_reader import CANONICAL_EMBEDDING_SPEC_ID


class _DummySpec:
    embedding_spec_id = CANONICAL_EMBEDDING_SPEC_ID


class _DummyEncoder:
    def build_spec(self):
        return _DummySpec()

    def encode_query(self, query: str):
        return np.ones(384, dtype=np.float32)


class _EngineCursor:
    def __init__(self, rows_by_id, time_rows):
        self._rows_by_id = rows_by_id
        self._time_rows = time_rows
        self._current = None

    def execute(self, sql, params=()):
        if "core_record_embeddings" in sql:
            self._current = [
                ("rec-a", CANONICAL_EMBEDDING_SPEC_ID, 0, 0.11),
                ("rec-b", CANONICAL_EMBEDDING_SPEC_ID, 0, 0.14),
            ]
        elif "websearch_to_tsquery" in sql:
            self._current = [("rec-a", 0.85)]
        elif "WHERE id = %s" in sql:
            self._current = [self._rows_by_id[params[0]]]
        elif "timestamp >= %s AND timestamp < %s" in sql:
            self._current = list(self._time_rows)
        else:
            self._current = []

    def fetchall(self):
        return list(self._current)

    def fetchone(self):
        return self._current[0] if self._current else None

    def close(self):
        pass


class _EngineConnection:
    def __init__(self, rows_by_id, time_rows):
        self._rows_by_id = rows_by_id
        self._time_rows = time_rows

    def set_session(self, readonly=False):
        pass

    def cursor(self):
        return _EngineCursor(self._rows_by_id, self._time_rows)


def _row(rec_id: str, ts_iso: str, source: str = "daylio"):
    ts = datetime.fromisoformat(ts_iso)
    return (
        rec_id,
        "4.0",
        None,
        "active",
        "note",
        source,
        f"alc:v1:{hashlib.sha256(hashlib.sha256(f'alc:v1:{source}:src-{rec_id}'.encode('utf-8')).hexdigest().encode('utf-8')).hexdigest()}",
        None,
        "c" * 64,
        "a" * 64,
        "b" * 64,
        None,
        ts,
        {"raw_text": f"texto {rec_id}", "normalized_text": f"texto {rec_id}"},
        [],
        [],
        [],
        {
            "origin_system": source,
            "ingestion_method": "csv_import",
            "ingestion_timestamp": ts.isoformat(),
            "parser_version": "1.0.0",
            "source_filename": f"{source}.csv",
        },
        1.0,
        1,
    )


def test_query_engine_returns_three_layers_and_composes_filters():
    r_a = _row("rec-a", "2025-03-10T10:00:00+00:00", "daylio")
    r_b = _row("rec-b", "2025-05-10T10:00:00+00:00", "chatgpt")
    conn = _EngineConnection({"rec-a": r_a, "rec-b": r_b}, [r_a, r_b])
    engine = QueryEngine(conn, _DummyEncoder())

    resp = engine.semantic_search(
        "rotina",
        limit=5,
        start=datetime(2025, 1, 1, tzinfo=timezone.utc),
        end=datetime(2025, 4, 1, tzinfo=timezone.utc),
    )
    assert resp.status == "ok"
    assert [r.id for r in resp.factual] == ["rec-a"]
    assert resp.structural["record_ids"] == ["rec-a"]
    assert resp.derived["evidence_backed"] is True


def test_query_engine_returns_exact_empty_evidence_message():
    conn = _EngineConnection({}, [])
    engine = QueryEngine(conn, _DummyEncoder())

    resp = engine.by_time(
        datetime(2020, 1, 1, tzinfo=timezone.utc),
        datetime(2020, 1, 2, tzinfo=timezone.utc),
    )
    assert resp.status == "empty"
    assert resp.message == "Ausência de evidência no Core para esta consulta"
    assert resp.factual == []
