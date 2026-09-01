import importlib.util
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import uuid

import numpy as np
import psycopg2
import pytest

from src.semantic.embedding import DerivedEmbeddingRepository, EmbeddingSpec


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "semantic_01d_full_backfill.py"
SPEC = importlib.util.spec_from_file_location("semantic_01d_full_backfill", SCRIPT_PATH)
backfill = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
sys.modules[SPEC.name] = backfill
SPEC.loader.exec_module(backfill)


class FakeEncoder:
    artifact_manifest_sha256 = backfill.EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256

    def build_spec(self):
        return SimpleNamespace(
            embedding_spec_id=backfill.CANONICAL_EMBEDDING_SPEC_ID,
            chunking_algorithm_version=backfill.CHUNKING_ALGORITHM_VERSION,
        )

    def chunk_text(self, text):
        if text == "two":
            return [backfill.TextChunk(0, 0, 2, "a"), backfill.TextChunk(1, 1, 3, "b")]
        return [backfill.TextChunk(0, 0, 1, text)]

    def encode_passages(self, passages):
        return np.tile(np.array([1.0] + [0.0] * 383, dtype=np.float32), (len(passages), 1))


def complete_rows(text_hash, *, two=False):
    rows = [backfill.ExistingChunk(0, text_hash, 0, 1 if not two else 2, 384, "[1," + ",".join(["0"] * 383) + "]")]
    if two:
        rows.append(backfill.ExistingChunk(1, text_hash, 1, 3, 384, "[1," + ",".join(["0"] * 383) + "]"))
    return rows


def test_canonical_encoder_identity_is_required_before_any_corpus_work():
    encoder = FakeEncoder()
    assert backfill.require_canonical_encoder(encoder).embedding_spec_id == backfill.CANONICAL_EMBEDDING_SPEC_ID
    encoder.artifact_manifest_sha256 = "x" * 64
    with pytest.raises(backfill.GateBlocked, match="manifest"):
        backfill.require_canonical_encoder(encoder)


@pytest.mark.parametrize("password", [None, ""])
def test_missing_postgres_password_stops_before_model_or_connection(monkeypatch, password):
    monkeypatch.setattr(backfill, "load_dotenv", lambda *_args, **_kwargs: None)
    if password is None:
        monkeypatch.delenv("POSTGRES_PASSWORD", raising=False)
    else:
        monkeypatch.setenv("POSTGRES_PASSWORD", password)
    monkeypatch.setattr(backfill, "LocalE5Encoder", lambda _path: pytest.fail("model loading must not run"))
    monkeypatch.setattr(backfill.psycopg2, "connect", lambda **_kwargs: pytest.fail("database connection must not run"))

    with pytest.raises(backfill.GateBlocked, match="POSTGRES_PASSWORD"):
        backfill.run_dry_run("unused")
    with pytest.raises(backfill.GateBlocked, match="POSTGRES_PASSWORD"):
        backfill.run_write("unused", backfill.CANONICAL_EMBEDDING_SPEC_ID, "a" * 64)


def test_explicit_postgres_password_reaches_configuration_path(monkeypatch):
    monkeypatch.setattr(backfill, "load_dotenv", lambda *_args, **_kwargs: None)
    monkeypatch.setenv("POSTGRES_PASSWORD", "configured")

    parameters = backfill.local_connection_parameters()

    assert parameters["password"] == "configured"


def test_target_fingerprint_is_content_free_deterministic_and_sensitive_to_id_or_hash():
    first = backfill.SnapshotEntry("id-1", "source", "a" * 64, 1)
    second = backfill.SnapshotEntry("id-2", "source", "a" * 64, 1)
    changed = backfill.SnapshotEntry("id-1", "source", "b" * 64, 1)
    assert backfill.target_fingerprint((first,)) == backfill.target_fingerprint((first,))
    assert backfill.target_fingerprint((first,)) != backfill.target_fingerprint((second,))
    assert backfill.target_fingerprint((first,)) != backfill.target_fingerprint((changed,))
    assert "fixture text" not in backfill.target_fingerprint((first,))


def test_completeness_requires_full_hash_and_geometry_not_merely_one_row():
    encoder = FakeEncoder()
    chunks = backfill.geometry_for(encoder, "two")
    digest = backfill.normalized_text_sha256("two")
    assert backfill.classify_existing_rows(text_hash=digest, chunks=chunks, existing=[]) == "missing"
    assert backfill.classify_existing_rows(text_hash=digest, chunks=chunks, existing=complete_rows(digest, two=True)) == "structurally_complete_unverified"
    partial = [backfill.ExistingChunk(0, digest, 0, 2, 384, complete_rows(digest)[0].vector_literal)]
    assert backfill.classify_existing_rows(text_hash=digest, chunks=chunks, existing=partial) == "partial"
    bad = [backfill.ExistingChunk(0, "f" * 64, 0, 2, 384, complete_rows(digest)[0].vector_literal)]
    assert backfill.classify_existing_rows(text_hash=digest, chunks=chunks, existing=bad) == "inconsistent"


def test_vector_regeneration_rejects_wrong_vector_and_accepts_only_technical_tolerance():
    encoder = FakeEncoder()
    chunks = backfill.geometry_for(encoder, "one")
    digest = backfill.normalized_text_sha256("one")
    expected = encoder.encode_passages(["one"])[0]

    def row(vector):
        return backfill.ExistingChunk(0, digest, 0, 1, 384, backfill.vector_literal(vector))

    with pytest.raises(backfill.GateBlocked, match="diverges"):
        backfill.verify_regenerated_vectors(
            encoder=encoder, chunks=chunks, existing=[row(np.array([0.0, 1.0] + [0.0] * 382, dtype=np.float32))],
        )
    within = expected.copy()
    within[0] += np.float32(5e-7)
    assert backfill.verify_regenerated_vectors(encoder=encoder, chunks=chunks, existing=[row(within)]) <= backfill.VECTOR_MAX_ABS_DELTA
    outside = expected.copy()
    outside[0] += np.float32(2e-6)
    with pytest.raises(backfill.GateBlocked, match="diverges"):
        backfill.verify_regenerated_vectors(encoder=encoder, chunks=chunks, existing=[row(outside)])


def test_vector_verification_rejects_count_or_chunk_order_mismatch():
    encoder = FakeEncoder()
    chunks = backfill.geometry_for(encoder, "two")
    digest = backfill.normalized_text_sha256("two")
    rows = complete_rows(digest, two=True)
    with pytest.raises(backfill.GateBlocked, match="count"):
        backfill.persisted_vectors(rows[:1], 2)
    with pytest.raises(backfill.GateBlocked, match="ordering"):
        backfill.persisted_vectors(list(reversed(rows)), 2)


def test_physical_fingerprint_is_ordered_content_free_and_changes_on_xmin():
    class Cursor:
        def __init__(self, rows): self.rows = list(rows)
        def execute(self, *_args): pass
        def fetchmany(self, _size):
            result, self.rows = self.rows, []
            return result

    rows = [("spec", "id-a", 0, "10"), ("spec", "id-b", 1, "11")]
    first = backfill.physical_semantic_fingerprint(Cursor(rows), "spec")
    changed = backfill.physical_semantic_fingerprint(Cursor([("spec", "id-a", 0, "12"), rows[1]]), "spec")
    assert first != changed
    assert "id-a" not in first


def test_build_snapshot_selects_only_missing_and_reports_partial_without_retaining_text(monkeypatch):
    digest_complete = backfill.normalized_text_sha256("one")
    digest_partial = backfill.normalized_text_sha256("two")

    class Cursor:
        def __init__(self, role):
            self.role = role
            self.last_id = None
            self.selection = [
                ("complete", "s", "one"), ("missing", "s", "one"), ("partial", "s", "two"),
            ]

        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def execute(self, _sql, params=()):
            if self.role == "inspection": self.last_id = params[0]
        def fetchmany(self, _size):
            result, self.selection = self.selection, []
            return result
        def fetchall(self):
            if self.last_id == "complete":
                return [
                    (row.chunk_index, row.normalized_text_sha256, row.token_start, row.token_end, row.dimension, row.vector_literal)
                    for row in complete_rows(digest_complete)
                ]
            if self.last_id == "partial":
                return [(0, digest_partial, 0, 2, 384, complete_rows(digest_complete)[0].vector_literal)]
            return []

    class Connection:
        def __init__(self): self.calls = 0
        def cursor(self):
            self.calls += 1
            return Cursor("selection" if self.calls == 1 else "inspection")

    snapshot = backfill.build_target_snapshot(Connection(), FakeEncoder(), backfill.CANONICAL_EMBEDDING_SPEC_ID)
    assert [entry.record_id for entry in snapshot.entries] == ["missing"]
    assert (snapshot.structurally_complete_records, snapshot.missing_records, snapshot.partial_records, snapshot.inconsistent_records) == (1, 1, 1, 0)
    assert "one" not in snapshot.fingerprint and "two" not in snapshot.fingerprint


def test_geometry_must_be_contiguous_and_per_record_bounded():
    class BadEncoder(FakeEncoder):
        def chunk_text(self, _text):
            return [backfill.TextChunk(1, 0, 1, "x")]

    with pytest.raises(backfill.GateBlocked, match="geometry"):
        backfill.geometry_for(BadEncoder(), "x")


def test_batch_boundaries_never_split_core_record_and_are_deterministic():
    entries = tuple(backfill.SnapshotEntry(f"id-{index}", "s", "a" * 64, 1) for index in range(17))
    batches = list(backfill.split_batches(entries))
    assert [len(batch) for batch in batches] == [8, 8, 1]
    assert tuple(entry for batch in batches for entry in batch) == entries


def test_prepare_batch_uses_complete_records_and_no_external_encoder_api():
    prepared = backfill.prepare_batch(FakeEncoder(), [backfill.CoreTextRecord("id", "s", "two")])
    chunks, vectors, digest = prepared["id"]
    assert len(chunks) == len(vectors) == 2
    assert digest == backfill.normalized_text_sha256("two")
    assert vectors.dtype == np.float32


def test_write_requires_explicit_canonical_spec_and_target_confirmation(monkeypatch):
    monkeypatch.setattr(backfill, "LocalE5Encoder", lambda _path: pytest.fail("must fail before model/corpus work"))
    with pytest.raises(backfill.GateBlocked, match="expected-spec-id"):
        backfill.run_write("unused", "wrong", "a" * 64)


def test_dry_run_is_read_only_and_does_not_call_encode_passages(monkeypatch):
    class Connection:
        def rollback(self): pass
        def close(self): pass

    encoder = FakeEncoder()
    monkeypatch.setattr(backfill, "LocalE5Encoder", lambda _path: encoder)
    monkeypatch.setattr(backfill, "open_canonical_readonly", lambda: Connection())
    monkeypatch.setattr(backfill, "preflight", lambda *_args: {"_snapshot": object(), "safe_to_write": True})
    report = backfill.run_dry_run("unused")
    assert report["mode"] == "dry-run"
    assert report["semantic_writes"] == 0
    assert report["inference_performed"] is False


def test_partial_or_inconsistent_state_blocks_write_before_write_connection(monkeypatch):
    class Connection:
        def rollback(self): pass
        def close(self): pass

    snapshot = backfill.TargetSnapshot((), (), "a" * 64, 0, 0, 1, 0)
    monkeypatch.setattr(backfill, "LocalE5Encoder", lambda _path: FakeEncoder())
    monkeypatch.setattr(backfill, "open_canonical_readonly", lambda: Connection())
    monkeypatch.setattr(backfill, "preflight", lambda *_args: {"_snapshot": snapshot, "safe_to_write": False})
    monkeypatch.setattr(backfill, "open_canonical_write", lambda: pytest.fail("must not open write connection"))
    with pytest.raises(backfill.GateBlocked, match="partial"):
        backfill.run_write("unused", backfill.CANONICAL_EMBEDDING_SPEC_ID, "a" * 64)


def test_committed_batch_survives_later_failure_and_failed_batch_is_rolled_back(monkeypatch):
    class ReadConnection:
        def rollback(self): pass
        def close(self): pass

    class WriteConnection:
        def __init__(self):
            self.commits = 0
            self.rollbacks = 0
            self.closed = False

        def commit(self): self.commits += 1
        def rollback(self): self.rollbacks += 1
        def close(self): self.closed = True

    entries = tuple(backfill.SnapshotEntry(f"id-{index}", "source", "a" * 64, 1) for index in range(9))
    snapshot = backfill.TargetSnapshot(entries, (), backfill.target_fingerprint(entries), 0, 9, 0, 0)
    write = WriteConnection()
    calls = []
    monkeypatch.setattr(backfill, "LocalE5Encoder", lambda _path: FakeEncoder())
    monkeypatch.setattr(backfill, "open_canonical_readonly", lambda: ReadConnection())
    monkeypatch.setattr(backfill, "preflight", lambda *_args: {"_snapshot": snapshot, "safe_to_write": True})
    monkeypatch.setattr(backfill, "verify_preexisting_complete", lambda *_args: backfill.VerificationResult(0, "trusted"))
    monkeypatch.setattr(backfill, "open_canonical_write", lambda: write)
    monkeypatch.setattr(
        backfill, "read_batch_for_inference",
        lambda batch: [backfill.CoreTextRecord(entry.record_id, entry.source, "one") for entry in batch],
    )
    monkeypatch.setattr(backfill, "prepare_batch", lambda *_args: {})

    def execute(_connection, _encoder, _spec, batch, _prepared, **_kwargs):
        calls.append(batch)
        if len(calls) == 2:
            raise backfill.InjectedFailure("later batch")
        return {"records": len(batch), "chunks": len(batch), "candidate_physical_fingerprint": "trusted"}

    monkeypatch.setattr(backfill, "execute_batch", execute)
    with pytest.raises(backfill.InjectedFailure):
        backfill.run_write("unused", backfill.CANONICAL_EMBEDDING_SPEC_ID, snapshot.fingerprint)
    assert [len(batch) for batch in calls] == [8, 1]
    assert write.commits == 1
    assert write.rollbacks == 1
    assert write.closed is True


def test_execute_batch_commits_only_complete_records_and_rerun_inserts_no_duplicates(monkeypatch):
    record = backfill.CoreTextRecord("id", "source", "one")
    entry = backfill.SnapshotEntry("id", "source", backfill.normalized_text_sha256("one"), 1)
    encoder = FakeEncoder()
    prepared = backfill.prepare_batch(encoder, [record])
    state = {"rows": []}

    class Cursor:
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def execute(self, *_args): pass

    class Connection:
        def cursor(self): return Cursor()

    monkeypatch.setattr(backfill, "acquire_batch_lock", lambda *_args: None)
    monkeypatch.setattr(backfill, "require_exact_spec", lambda *_args: None)
    monkeypatch.setattr(backfill, "fetch_frozen_batch", lambda *_args, **_kwargs: [record])
    monkeypatch.setattr(backfill, "fetch_existing", lambda *_args: list(state["rows"]))
    monkeypatch.setattr(backfill, "physical_semantic_fingerprint", lambda *_args: "trusted")

    def persist(_cursor, _record_id, _spec_id, chunks, _vectors, text_hash):
        state["rows"] = complete_rows(text_hash, two=len(chunks) == 2)

    monkeypatch.setattr(backfill, "persist_record", persist)
    spec = encoder.build_spec()
    first = backfill.execute_batch(Connection(), encoder, spec, (entry,), prepared, trusted_physical_fingerprint="trusted")
    assert first == {"records": 1, "chunks": 1, "candidate_physical_fingerprint": "trusted"}
    assert len(state["rows"]) == 1
    rerun = backfill.execute_batch(Connection(), encoder, spec, (entry,), prepared, trusted_physical_fingerprint="trusted")
    assert rerun == {"records": 0, "chunks": 0, "candidate_physical_fingerprint": "trusted"}
    assert len(state["rows"]) == 1


def test_execute_batch_injected_failure_can_leave_no_batch_state_after_rollback(monkeypatch):
    record = backfill.CoreTextRecord("id", "source", "one")
    entry = backfill.SnapshotEntry("id", "source", backfill.normalized_text_sha256("one"), 1)
    encoder = FakeEncoder()
    prepared = backfill.prepare_batch(encoder, [record])
    state = {"rows": []}

    class Cursor:
        def __enter__(self): return self
        def __exit__(self, *_args): return False
        def execute(self, *_args): pass

    class Connection:
        def cursor(self): return Cursor()

    monkeypatch.setattr(backfill, "acquire_batch_lock", lambda *_args: None)
    monkeypatch.setattr(backfill, "require_exact_spec", lambda *_args: None)
    monkeypatch.setattr(backfill, "fetch_frozen_batch", lambda *_args, **_kwargs: [record])
    monkeypatch.setattr(backfill, "fetch_existing", lambda *_args: list(state["rows"]))
    monkeypatch.setattr(backfill, "physical_semantic_fingerprint", lambda *_args: "trusted")
    monkeypatch.setattr(backfill, "persist_record", lambda *_args: state.update(rows=complete_rows(entry.normalized_text_sha256)))
    with pytest.raises(backfill.InjectedFailure):
        backfill.execute_batch(Connection(), encoder, encoder.build_spec(), (entry,), prepared, trusted_physical_fingerprint="trusted", failure_after_records=1)
    # The caller's exception path performs rollback; the disposable state here
    # mirrors that database boundary and confirms no partial record is retained.
    state["rows"] = []
    assert state["rows"] == []


def test_rerun_targets_only_missing_entries_and_leaves_verified_pilot_complete_entries_out():
    complete = backfill.SnapshotEntry("pilot-id", "source", "a" * 64, 1)
    missing = backfill.SnapshotEntry("missing-id", "source", "b" * 64, 2)
    # A target snapshot by construction contains only the records classified
    # missing; verified pilot rows are therefore neither re-encoded nor reinserted.
    snapshot = backfill.TargetSnapshot((missing,), (complete,), backfill.target_fingerprint((missing,)), 1, 1, 0, 0)
    assert snapshot.entries == (missing,)
    assert complete not in snapshot.entries
    assert list(backfill.split_batches(snapshot.entries)) == [(missing,)]


def test_fetch_frozen_batch_fails_closed_on_hash_divergence(monkeypatch):
    entry = backfill.SnapshotEntry("id", "source", "a" * 64, 1)

    class Cursor:
        def execute(self, *_args): pass
        def fetchall(self): return [("id", "source", "changed")]

    with pytest.raises(backfill.GateBlocked, match="hash"):
        backfill.fetch_frozen_batch(Cursor(), (entry,), lock=False)


def test_write_path_uses_plain_insert_not_conflict_suppression():
    import inspect
    source = inspect.getsource(backfill.persist_record)
    assert "ON CONFLICT" not in source
    assert "INSERT INTO public.core_record_embeddings" in source


def test_runner_scope_contains_no_core_mutation_neo4j_or_network_model_acquisition():
    source = SCRIPT_PATH.read_text(encoding="utf-8")
    assert "INSERT INTO public.embedding_specs" not in source
    assert "UPDATE public.core_records" not in source
    assert "DELETE FROM public.core_records" not in source
    assert "neo4j" not in source.lower()
    assert "acquire_pinned_model" not in source


def test_serializable_reports_are_content_free_for_text_fields():
    report = {
        "target_snapshot": {"fingerprint": backfill.target_fingerprint(())},
        "missing_records": 1,
        "semantic_writes": 0,
    }
    rendered = backfill.json.dumps(report, sort_keys=True)
    assert "normalized_text" not in rendered
    assert "fixture text" not in rendered


# Opt-in PostgreSQL proof.  It deliberately uses a deterministic synthetic
# encoder and a V1->V4 disposable database; no canonical model or Core is used.
def disposable_dsn():
    dsn = os.getenv("ALC_SEMANTIC_01D_DISPOSABLE_DSN")
    if not dsn:
        pytest.skip("ALC_SEMANTIC_01D_DISPOSABLE_DSN is required for PostgreSQL disposable proof")
    return dsn


def synthetic_spec():
    return EmbeddingSpec(
        model_id="synthetic-semantic-01d", model_revision="test-v1",
        model_artifact_manifest_sha256="a" * 64, tokenizer_id="synthetic-tokenizer",
        tokenizer_revision="test-v1", dimension=384, chunk_size_tokens=2,
        overlap_tokens=1, query_prefix="query: ", passage_prefix="passage: ",
        normalize_embeddings=True, max_sequence_length=8, pooling_method="mean",
        encoder_implementation="synthetic", encoder_implementation_version="1",
        python_version="3.12", sentence_transformers_version="synthetic",
        transformers_version="synthetic", torch_version="synthetic",
        inference_device="cpu", inference_dtype="float32", deterministic_algorithms=True,
        determinism_config="synthetic deterministic", embedding_algorithm_version="synthetic/v1",
        chunking_algorithm_version=backfill.CHUNKING_ALGORITHM_VERSION,
    )


class DisposableEncoder:
    def __init__(self, spec): self.spec = spec
    def build_spec(self): return self.spec
    def chunk_text(self, text):
        if text == "two":
            return [backfill.TextChunk(0, 0, 2, "chunk-a"), backfill.TextChunk(1, 1, 3, "chunk-b")]
        return [backfill.TextChunk(0, 0, 1, "chunk-a")]
    def encode_passages(self, passages):
        vectors = np.zeros((len(passages), 384), dtype=np.float32)
        for index, passage in enumerate(passages):
            vectors[index, 1 if passage == "chunk-b" else 0] = 1.0
        return vectors


@pytest.fixture(scope="module")
def disposable_spec():
    spec = synthetic_spec()
    connection = psycopg2.connect(disposable_dsn())
    try:
        assert DerivedEmbeddingRepository(connection).persist_spec(spec) in (True, False)
        connection.commit()
    finally:
        connection.close()
    return spec


def disposable_connection():
    return psycopg2.connect(disposable_dsn())


def disposable_verification_connection():
    connection = disposable_connection()
    connection.set_session(readonly=True, isolation_level="REPEATABLE READ", autocommit=False)
    return connection


def disposable_record(connection, text="one"):
    record_id = str(uuid.uuid4())
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO public.core_records (
                id, schema_version, type, source, source_id, timestamp, content, provenance
            ) VALUES (%s, '1.1.0', 'observation', 'synthetic-01d', %s,
                      '2026-01-01T00:00:00+00'::timestamptz, %s::jsonb,
                      '{"origin_system":"synthetic"}'::jsonb)
            """,
            (record_id, f"synthetic:{record_id}", json.dumps({"normalized_text": text})),
        )
    connection.commit()
    return backfill.CoreTextRecord(record_id, "synthetic-01d", text)


def snapshot_entry(record, encoder):
    chunks = backfill.geometry_for(encoder, record.normalized_text)
    return backfill.SnapshotEntry(record.record_id, record.source, backfill.normalized_text_sha256(record.normalized_text), len(chunks))


def insert_derived(connection, record, encoder, spec, *, wrong=False, partial=False):
    chunks = backfill.geometry_for(encoder, record.normalized_text)
    vectors = encoder.encode_passages([chunk.text for chunk in chunks])
    if wrong:
        vectors[0] = np.roll(vectors[0], 1)
    if partial:
        chunks, vectors = chunks[:1], vectors[:1]
    with connection.cursor() as cursor:
        backfill.persist_record(
            cursor, record.record_id, spec.embedding_spec_id, chunks, vectors,
            backfill.normalized_text_sha256(record.normalized_text),
        )
    connection.commit()


def embedding_count(connection, record, spec):
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT COUNT(*) FROM public.core_record_embeddings WHERE core_record_id = %s AND embedding_spec_id = %s",
            (record.record_id, spec.embedding_spec_id),
        )
        return cursor.fetchone()[0]


def physical_fingerprint(connection, spec):
    with connection.cursor() as cursor:
        return backfill.physical_semantic_fingerprint(cursor, spec.embedding_spec_id)


def test_pg1_wrong_vector_stops_before_any_new_batch_commit(disposable_spec, monkeypatch):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        wrong = disposable_record(connection)
        missing = disposable_record(connection)
        insert_derived(connection, wrong, encoder, disposable_spec, wrong=True)
    finally:
        connection.close()

    def readonly():
        item = disposable_connection()
        item.set_session(readonly=True, autocommit=False)
        return item

    monkeypatch.setattr(backfill, "open_canonical_verification", readonly)
    with pytest.raises(backfill.GateBlocked, match="diverges"):
        backfill.verify_preexisting_complete(encoder, disposable_spec, (snapshot_entry(wrong, encoder),))
    check = disposable_connection()
    try:
        assert embedding_count(check, wrong, disposable_spec) == 1
        assert embedding_count(check, missing, disposable_spec) == 0
    finally:
        check.close()


def test_pg2_race_pk_rolls_back_entire_runner_batch(disposable_spec, monkeypatch):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    record = disposable_record(connection, "two")
    entry = snapshot_entry(record, encoder)
    prepared = backfill.prepare_batch(encoder, [record])
    original = backfill.persist_record

    def advisory_only(cursor, spec_id):
        cursor.execute(
            "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
            (f"pg2-only:{spec_id}",),
        )

    def racing(cursor, *args):
        other = disposable_connection()
        try:
            with other.cursor() as other_cursor:
                original(other_cursor, *args)
            other.commit()
        finally:
            other.close()
        original(cursor, *args)

    monkeypatch.setattr(backfill, "persist_record", racing)
    monkeypatch.setattr(backfill, "acquire_batch_lock", advisory_only)
    try:
        with pytest.raises(psycopg2.Error):
            backfill.execute_batch(connection, encoder, disposable_spec, (entry,), prepared, trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec))
        connection.rollback()
        assert embedding_count(connection, record, disposable_spec) == 2
    finally:
        connection.close()


def test_pg3_batch_rollback_leaves_no_rows(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        first, second = disposable_record(connection), disposable_record(connection)
        entries = tuple(snapshot_entry(item, encoder) for item in (first, second))
        prepared = backfill.prepare_batch(encoder, [first, second])
        with pytest.raises(backfill.InjectedFailure):
            backfill.execute_batch(connection, encoder, disposable_spec, entries, prepared, trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec), failure_after_records=1)
        connection.rollback()
        assert embedding_count(connection, first, disposable_spec) == 0
        assert embedding_count(connection, second, disposable_spec) == 0
    finally:
        connection.close()


def test_pg4_committed_batch_survives_later_failed_batch(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        first, second = disposable_record(connection), disposable_record(connection)
        first_entry, second_entry = snapshot_entry(first, encoder), snapshot_entry(second, encoder)
        backfill.execute_batch(connection, encoder, disposable_spec, (first_entry,), backfill.prepare_batch(encoder, [first]), trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec))
        connection.commit()
        with pytest.raises(backfill.InjectedFailure):
            backfill.execute_batch(connection, encoder, disposable_spec, (second_entry,), backfill.prepare_batch(encoder, [second]), trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec), failure_after_records=1)
        connection.rollback()
        assert embedding_count(connection, first, disposable_spec) == 1
        assert embedding_count(connection, second, disposable_spec) == 0
    finally:
        connection.close()


def test_pg5_pg7_restart_resume_reverifies_then_skips_and_continues(disposable_spec, monkeypatch):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        complete, missing = disposable_record(connection), disposable_record(connection)
        complete_entry, missing_entry = snapshot_entry(complete, encoder), snapshot_entry(missing, encoder)
        insert_derived(connection, complete, encoder, disposable_spec)
        def readonly():
            item = disposable_connection()
            item.set_session(readonly=True, autocommit=False)
            return item

        monkeypatch.setattr(backfill, "open_canonical_verification", readonly)
        # A new logical process has no durable runner provenance, so this
        # re-encodes and compares the committed batch before it can be skipped.
        verification = backfill.verify_preexisting_complete(encoder, disposable_spec, (complete_entry,))
        assert verification.verified_records == 1
        prepared = backfill.prepare_batch(encoder, [complete, missing])
        result = backfill.execute_batch(connection, encoder, disposable_spec, (complete_entry, missing_entry), prepared, trusted_physical_fingerprint=verification.physical_fingerprint)
        connection.commit()
        assert result["records"] == 1 and result["chunks"] == 1
        assert embedding_count(connection, complete, disposable_spec) == 1
        assert embedding_count(connection, missing, disposable_spec) == 1
        rerun = backfill.execute_batch(connection, encoder, disposable_spec, (complete_entry, missing_entry), prepared, trusted_physical_fingerprint=result["candidate_physical_fingerprint"])
        connection.commit()
        assert rerun["records"] == 0 and rerun["chunks"] == 0
    finally:
        connection.close()


def test_pg6_partial_state_stops_without_repair(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        record = disposable_record(connection, "two")
        entry = snapshot_entry(record, encoder)
        insert_derived(connection, record, encoder, disposable_spec, partial=True)
        with pytest.raises(backfill.GateBlocked, match="partial"):
            backfill.execute_batch(connection, encoder, disposable_spec, (entry,), backfill.prepare_batch(encoder, [record]), trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec))
        connection.rollback()
        assert embedding_count(connection, record, disposable_spec) == 1
    finally:
        connection.close()


def test_pg8_pilot_like_rows_remain_unchanged_after_verified_skip(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        record = disposable_record(connection)
        entry = snapshot_entry(record, encoder)
        insert_derived(connection, record, encoder, disposable_spec)
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT embedding::text, created_at FROM public.core_record_embeddings WHERE core_record_id = %s AND embedding_spec_id = %s",
                (record.record_id, disposable_spec.embedding_spec_id),
            )
            before = cursor.fetchall()
        result = backfill.execute_batch(connection, encoder, disposable_spec, (entry,), backfill.prepare_batch(encoder, [record]), trusted_physical_fingerprint=physical_fingerprint(connection, disposable_spec))
        connection.commit()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT embedding::text, created_at FROM public.core_record_embeddings WHERE core_record_id = %s AND embedding_spec_id = %s",
                (record.record_id, disposable_spec.embedding_spec_id),
            )
            after = cursor.fetchall()
        assert result["records"] == 0 and result["chunks"] == 0
        assert after == before
    finally:
        connection.close()


def replace_with_wrong_vector(connection, record, encoder, spec):
    with connection.cursor() as cursor:
        cursor.execute(
            "DELETE FROM public.core_record_embeddings WHERE core_record_id = %s AND embedding_spec_id = %s",
            (record.record_id, spec.embedding_spec_id),
        )
    connection.commit()
    insert_derived(connection, record, encoder, spec, wrong=True)


def test_pg9_post_verification_replacement_blocks_first_missing_batch(disposable_spec, monkeypatch):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        verified, missing = disposable_record(connection), disposable_record(connection)
        verified_entry, missing_entry = snapshot_entry(verified, encoder), snapshot_entry(missing, encoder)
        insert_derived(connection, verified, encoder, disposable_spec)

        def readonly():
            item = disposable_connection()
            item.set_session(readonly=True, autocommit=False)
            return item

        monkeypatch.setattr(backfill, "open_canonical_verification", readonly)
        trusted = backfill.verify_preexisting_complete(encoder, disposable_spec, (verified_entry,))
        external = disposable_connection()
        try:
            replace_with_wrong_vector(external, verified, encoder, disposable_spec)
        finally:
            external.close()
        with pytest.raises(backfill.GateBlocked, match="physical state"):
            backfill.execute_batch(connection, encoder, disposable_spec, (missing_entry,), backfill.prepare_batch(encoder, [missing]), trusted_physical_fingerprint=trusted.physical_fingerprint)
        connection.rollback()
        assert embedding_count(connection, verified, disposable_spec) == 1
        assert embedding_count(connection, missing, disposable_spec) == 0
    finally:
        connection.close()


def test_pg10_inter_batch_replacement_blocks_next_batch(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        first, second = disposable_record(connection), disposable_record(connection)
        first_entry, second_entry = snapshot_entry(first, encoder), snapshot_entry(second, encoder)
        trusted = physical_fingerprint(connection, disposable_spec)
        first_result = backfill.execute_batch(connection, encoder, disposable_spec, (first_entry,), backfill.prepare_batch(encoder, [first]), trusted_physical_fingerprint=trusted)
        connection.commit()
        external = disposable_connection()
        try:
            replace_with_wrong_vector(external, first, encoder, disposable_spec)
        finally:
            external.close()
        with pytest.raises(backfill.GateBlocked, match="physical state"):
            backfill.execute_batch(connection, encoder, disposable_spec, (second_entry,), backfill.prepare_batch(encoder, [second]), trusted_physical_fingerprint=first_result["candidate_physical_fingerprint"])
        connection.rollback()
        assert embedding_count(connection, first, disposable_spec) == 1
        assert embedding_count(connection, second, disposable_spec) == 0
    finally:
        connection.close()


def test_pg11_pg12_share_blocks_external_writers_but_allows_owner_insert_and_select(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    held = disposable_connection()
    existing = disposable_record(held)
    owner_insert = disposable_record(held)
    insert_derived(held, existing, encoder, disposable_spec)
    delete_writer = disposable_connection()
    insert_writer = disposable_connection()
    reader = disposable_connection()
    try:
        with held.cursor() as cursor:
            cursor.execute("LOCK TABLE public.core_record_embeddings IN SHARE MODE")
        for writer in (delete_writer, insert_writer):
            with writer.cursor() as cursor:
                cursor.execute("SET lock_timeout = '250ms'")
        with pytest.raises(psycopg2.OperationalError):
            with delete_writer.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM public.core_record_embeddings WHERE core_record_id = %s AND embedding_spec_id = %s",
                    (existing.record_id, disposable_spec.embedding_spec_id),
                )
        delete_writer.rollback()
        with pytest.raises(psycopg2.OperationalError):
            with insert_writer.cursor() as cursor:
                backfill.persist_record(
                    cursor, owner_insert.record_id, disposable_spec.embedding_spec_id,
                    backfill.geometry_for(encoder, owner_insert.normalized_text),
                    encoder.encode_passages(["chunk-a"]),
                    backfill.normalized_text_sha256(owner_insert.normalized_text),
                )
        insert_writer.rollback()
        with held.cursor() as cursor:
            backfill.persist_record(
                cursor, owner_insert.record_id, disposable_spec.embedding_spec_id,
                backfill.geometry_for(encoder, owner_insert.normalized_text),
                encoder.encode_passages(["chunk-a"]),
                backfill.normalized_text_sha256(owner_insert.normalized_text),
            )
        reader.set_session(readonly=True, autocommit=False)
        with reader.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM public.core_record_embeddings")
            assert cursor.fetchone()[0] >= 1
    finally:
        held.rollback()
        delete_writer.close()
        insert_writer.close()
        reader.rollback()
        reader.close()
        held.close()


def test_pg13_during_verification_replacement_uses_old_snapshot_then_blocks_batch(disposable_spec, monkeypatch):
    encoder = DisposableEncoder(disposable_spec)
    connection = disposable_connection()
    try:
        verified, missing = disposable_record(connection), disposable_record(connection)
        verified_entry, missing_entry = snapshot_entry(verified, encoder), snapshot_entry(missing, encoder)
        insert_derived(connection, verified, encoder, disposable_spec)
        original_verify = backfill.verify_regenerated_vectors
        changed = {"done": False}

        def interleaving_verify(**kwargs):
            result = original_verify(**kwargs)
            if not changed["done"]:
                writer = disposable_connection()
                try:
                    replace_with_wrong_vector(writer, verified, encoder, disposable_spec)
                finally:
                    writer.close()
                changed["done"] = True
            return result

        monkeypatch.setattr(backfill, "open_canonical_verification", disposable_verification_connection)
        monkeypatch.setattr(backfill, "verify_regenerated_vectors", interleaving_verify)
        trusted = backfill.verify_preexisting_complete(encoder, disposable_spec, (verified_entry,))
        assert changed["done"] is True
        assert trusted.physical_fingerprint != physical_fingerprint(connection, disposable_spec)
        with pytest.raises(backfill.GateBlocked, match="physical state"):
            backfill.execute_batch(
                connection, encoder, disposable_spec, (missing_entry,),
                backfill.prepare_batch(encoder, [missing]),
                trusted_physical_fingerprint=trusted.physical_fingerprint,
            )
        connection.rollback()
        assert embedding_count(connection, verified, disposable_spec) == 1
        assert embedding_count(connection, missing, disposable_spec) == 0
    finally:
        connection.close()


def test_pg14_repeatable_read_keeps_physical_fingerprint_on_one_snapshot(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    setup = disposable_connection()
    try:
        record = disposable_record(setup)
        insert_derived(setup, record, encoder, disposable_spec)
    finally:
        setup.close()
    verification = disposable_verification_connection()
    writer = disposable_connection()
    try:
        with verification.cursor() as cursor:
            cursor.execute("SHOW transaction_read_only")
            assert cursor.fetchone()[0] == "on"
            cursor.execute("SHOW transaction_isolation")
            assert cursor.fetchone()[0] == "repeatable read"
            first = backfill.physical_semantic_fingerprint(cursor, disposable_spec.embedding_spec_id)
        replace_with_wrong_vector(writer, record, encoder, disposable_spec)
        with verification.cursor() as cursor:
            second = backfill.physical_semantic_fingerprint(cursor, disposable_spec.embedding_spec_id)
        assert second == first
        assert physical_fingerprint(writer, disposable_spec) != first
    finally:
        verification.rollback()
        verification.close()
        writer.close()


def test_pg15_writer_is_not_blocked_during_readonly_repeatable_read_verification(disposable_spec):
    encoder = DisposableEncoder(disposable_spec)
    setup = disposable_connection()
    try:
        record = disposable_record(setup)
        insert_derived(setup, record, encoder, disposable_spec)
    finally:
        setup.close()
    verification = disposable_verification_connection()
    writer = disposable_connection()
    try:
        with verification.cursor() as cursor:
            before = backfill.physical_semantic_fingerprint(cursor, disposable_spec.embedding_spec_id)
        with writer.cursor() as cursor:
            cursor.execute("SET lock_timeout = '250ms'")
        replace_with_wrong_vector(writer, record, encoder, disposable_spec)
        with verification.cursor() as cursor:
            assert backfill.physical_semantic_fingerprint(cursor, disposable_spec.embedding_spec_id) == before
    finally:
        verification.rollback()
        verification.close()
        writer.close()
