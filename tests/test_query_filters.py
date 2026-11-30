from datetime import datetime, timezone
import hashlib
import pytest

from src.core.schema_models import CoreRecord, Content, Provenance
from src.query.filters import is_alc_meta_noise, sanitize_export_artifacts, filter_and_sanitize_records
from src.query.query_engine import QueryEngine
from src.query.semantic_record_reader import CANONICAL_EMBEDDING_SPEC_ID


class _DummySpec:
    embedding_spec_id = CANONICAL_EMBEDDING_SPEC_ID


class _DummyEncoder:
    def build_spec(self):
        return _DummySpec()

    def encode_query(self, query: str):
        import numpy as np
        return np.ones(384, dtype=np.float32)


class _FilterEngineCursor:
    def __init__(self, rows):
        self._rows = rows

    def execute(self, sql, params=()):
        if "timestamp >= %s AND timestamp < %s" in sql:
            self._current = list(self._rows)
        elif "core_record_embeddings" in sql:
            self._current = [(r[0], CANONICAL_EMBEDDING_SPEC_ID, 0, 0.1) for r in self._rows]
        elif "websearch_to_tsquery" in sql:
            self._current = [(r[0], 0.9) for r in self._rows]
        else:
            self._current = []

    def fetchall(self):
        return list(self._current)

    def fetchone(self):
        return self._current[0] if self._current else None

    def close(self):
        pass


class _FilterEngineConnection:
    def __init__(self, rows):
        self._rows = rows

    def set_session(self, readonly=False):
        pass

    def cursor(self):
        return _FilterEngineCursor(self._rows)


def _row(rec_id: str, ts_iso: str, source: str = "daylio", text: str = ""):
    ts = datetime.fromisoformat(ts_iso)
    return (
        rec_id,
        "4.0",
        None,
        "active",
        "observation",
        source,
        f"alc:v1:{hashlib.sha256(hashlib.sha256(f'alc:v1:{source}:src-{rec_id}'.encode('utf-8')).hexdigest().encode('utf-8')).hexdigest()}",
        None,
        "c" * 64,
        "a" * 64,
        "b" * 64,
        None,
        ts,
        {"raw_text": text, "normalized_text": text},
        [],
        [],
        [],
        {
            "origin_system": source,
            "ingestion_method": "test",
            "ingestion_timestamp": ts.isoformat(),
            "parser_version": "1.0.0",
        },
        1.0,
        1,
    )


def test_is_alc_meta_noise():
    prov = Provenance(
        origin_system="chatgpt",
        ingestion_method="test",
        ingestion_timestamp=datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc),
        parser_version="1.0",
    )
    rec_meta = CoreRecord(
        id="rec-meta",
        type="observation",
        source="chatgpt",
        source_id="s1",
        timestamp=datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc),
        content=Content(raw_text="Running pytest and checking blueprint roadmap for ALC.", normalized_text="running pytest and checking blueprint roadmap for alc"),
        provenance=prov,
        confidence=1.0,
    )
    rec_personal = CoreRecord(
        id="rec-pers",
        type="observation",
        source="daylio",
        source_id="s2",
        timestamp=datetime(2026, 6, 1, 10, 0, tzinfo=timezone.utc),
        content=Content(raw_text="Fui caminhar no parque com meus amigos e almocei comida japonesa.", normalized_text="fui caminhar no parque com meus amigos e almocei comida japonesa"),
        provenance=prov,
        confidence=1.0,
    )

    assert is_alc_meta_noise(rec_meta) is True
    assert is_alc_meta_noise(rec_personal) is False


def test_sanitize_export_artifacts():
    dirty_text = "reasoning_recap: thought: activity = happy mood = good date = 2026-06-01 parts = null text = null Meu dia foi produtivo."
    cleaned = sanitize_export_artifacts(dirty_text)
    assert "reasoning_recap" not in cleaned
    assert "activity" not in cleaned
    assert "mood" not in cleaned
    assert "parts = null" not in cleaned
    assert "Meu dia foi produtivo." in cleaned


def test_query_engine_filtering_and_sanitization_integration():
    r1 = _row("rec-1", "2026-06-01T10:00:00+00:00", "daylio", "reasoning_recap: activity = productive mood = great Almocei com a família.")
    r2 = _row("rec-2", "2026-06-01T10:00:00+00:00", "chatgpt", "Running pytest for ALC core schema migration.")

    conn = _FilterEngineConnection([r1, r2])
    encoder = _DummyEncoder()
    engine = QueryEngine(conn, encoder)

    # 1. Default (inclusive: False, False) -> returns both records unmutated
    resp_default = engine.by_time(datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc), datetime(2026, 6, 2, 0, 0, tzinfo=timezone.utc))
    assert resp_default.status == "ok"
    assert len(resp_default.factual) == 2
    assert resp_default.derived["meta_noise_filtered_count"] == 0
    assert resp_default.derived["sanitized_record_count"] == 0

    # 2. Active filtering and sanitization (exclude_meta_noise=True, sanitize_text=True)
    resp_filtered = engine.by_time(
        datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc),
        datetime(2026, 6, 2, 0, 0, tzinfo=timezone.utc),
        exclude_meta_noise=True,
        sanitize_text=True,
    )
    assert resp_filtered.status == "ok"
    assert len(resp_filtered.factual) == 1
    assert resp_filtered.factual[0].id == "rec-1"
    assert "reasoning_recap" not in resp_filtered.factual[0].content.normalized_text
    assert resp_filtered.derived["meta_noise_filtered_count"] == 1
    assert resp_filtered.derived["sanitized_record_count"] == 1
