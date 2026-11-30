import hashlib
import hashlib as _hashlib


def _valid_sha256_source_id(seed: str) -> str:
    return _hashlib.sha256(seed.encode('utf-8')).hexdigest()

from datetime import datetime, timezone
import numpy as np
import pytest

from src.query.hybrid_record_reader import HybridRecordReader
from src.query.semantic_record_reader import CANONICAL_EMBEDDING_SPEC_ID, COMPATIBLE_EMBEDDING_SPEC_IDS, LINUX_RUNTIME_EMBEDDING_SPEC_ID


class _DummySpec:
    embedding_spec_id = CANONICAL_EMBEDDING_SPEC_ID


class _DummyEncoder:
    def build_spec(self):
        return _DummySpec()

    def encode_query(self, query: str):
        return np.ones(384, dtype=np.float32)


class _FakeCursor:
    def __init__(self, responses):
        self._responses = responses
        self._current = None

    def execute(self, sql, params=()):
        if "core_record_embeddings" in sql:
            self._current = self._responses["semantic"]
        elif "websearch_to_tsquery" in sql:
            self._current = self._responses["lexical"]
        elif "WHERE id = %s" in sql:
            rec_id = params[0]
            self._current = [self._responses["records"][rec_id]]
        else:
            self._current = []

    def fetchall(self):
        return list(self._current)

    def fetchone(self):
        return self._current[0] if self._current else None

    def close(self):
        pass


class _FakeConnection:
    def __init__(self, responses):
        self.readonly_called = False
        self._responses = responses

    def set_session(self, readonly=False):
        if readonly:
            self.readonly_called = True

    def cursor(self):
        return _FakeCursor(self._responses)


def _record_row(rec_id: str):
    ts = datetime(2025, 1, 1, tzinfo=timezone.utc)
    return (
        rec_id,
        "4.0",
        None,
        "active",
        "note",
        "daylio",
        f"alc:v1:{hashlib.sha256(f'alc:v1:daylio:src-{rec_id}'.encode('utf-8')).hexdigest()}",
        None,
        "c" * 64,
        "a" * 64,
        "b" * 64,
        None,
        ts,
        {
            "raw_text": f"texto {rec_id}",
            "normalized_text": f"texto {rec_id}",
        },
        [],
        [],
        [],
        {
            "origin_system": "daylio",
            "ingestion_method": "csv_import",
            "ingestion_timestamp": ts.isoformat(),
            "parser_version": "1.0.0",
            "source_filename": "daylio.csv",
        },
        1.0,
        1,
    )


def test_hybrid_reader_enforces_readonly_and_fuses_rrf_deterministically():
    responses = {
        "semantic": [
            ("rec-1", CANONICAL_EMBEDDING_SPEC_ID, 0, 0.10),
            ("rec-2", CANONICAL_EMBEDDING_SPEC_ID, 1, 0.12),
        ],
        "lexical": [
            ("rec-2", 0.90),
            ("rec-3", 0.50),
        ],
        "records": {
            "rec-1": _record_row("rec-1"),
            "rec-2": _record_row("rec-2"),
            "rec-3": _record_row("rec-3"),
        },
    }
    conn = _FakeConnection(responses)
    reader = HybridRecordReader(conn, _DummyEncoder(), rrf_k=60)
    assert conn.readonly_called is True

    hits = reader.search("termo teste", limit=3, candidate_pool=10)
    assert [h.core_record_id for h in hits] == ["rec-2", "rec-1", "rec-3"]
    assert hits[0].semantic_rank == 2
    assert hits[0].lexical_rank == 1
    assert pytest.approx(hits[0].rrf_score) == (1.0 / 62.0) + (1.0 / 61.0)
    assert hits[1].lexical_rank is None
    assert hits[2].semantic_rank is None


def test_hybrid_reader_rejects_non_canonical_spec():
    class _BadSpec:
        embedding_spec_id = "0" * 64

    class _BadEncoder(_DummyEncoder):
        def build_spec(self):
            return _BadSpec()

    conn = _FakeConnection({})
    reader = HybridRecordReader(conn, _BadEncoder())
    with pytest.raises(ValueError, match="canonical semantic spec"):
        reader.search("teste")


def test_hybrid_reader_accepts_linux_runtime_compatible_spec():
    from tests.test_hybrid_record_reader import _DummyConnection, _DummyEncoder, _make_record

    class _LinuxSpec:
        embedding_spec_id = LINUX_RUNTIME_EMBEDDING_SPEC_ID

    class _LinuxEncoder(_DummyEncoder):
        def build_spec(self):
            return _LinuxSpec()

    rec = _make_record("rec-keep-1")
    conn = _DummyConnection(
        {
            "semantic": [("rec-keep-1", LINUX_RUNTIME_EMBEDDING_SPEC_ID, 0, 0.08)],
            "lexical": [("rec-keep-1", 0.85)],
        },
        {"rec-keep-1": rec},
    )
    reader = HybridRecordReader(conn, _LinuxEncoder())
    hits = reader.search("nota keep", limit=5)
    assert len(hits) == 1
    assert hits[0].embedding_spec_id == LINUX_RUNTIME_EMBEDDING_SPEC_ID
