import importlib.util
import json
import os
from dataclasses import replace
from pathlib import Path
import sys
from types import SimpleNamespace

import psycopg2
import pytest


SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "semantic_01c_bounded_pilot.py"
SPEC = importlib.util.spec_from_file_location("semantic_01c_bounded_pilot", SCRIPT_PATH)
pilot = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
sys.modules[SPEC.name] = pilot
SPEC.loader.exec_module(pilot)


def test_selection_contract_is_bounded_and_does_not_include_text_in_counts():
    selected = [
        pilot.SelectedRecord(str(index), "source-a", 1 + (index % 4), "private")
        for index in range(16)
    ]
    counts = pilot.selection_counts(selected)
    assert counts["total_records"] == 16
    assert counts["by_source"] == {"source-a": 16}
    assert "private" not in str(counts)


def test_percentile_uses_stable_nearest_rank():
    assert pilot.percentile([1, 2, 3, 4, 5], 0.95) == 5
    assert pilot.percentile([1, 2, 3, 4, 5], 0.5) == 3


def test_nonlocal_postgres_endpoint_is_rejected(monkeypatch):
    monkeypatch.setenv("POSTGRES_HOST", "postgres.example.test")
    with pytest.raises(pilot.GateBlocked, match="not configured as local"):
        pilot.local_connection_parameters()


def test_write_mode_requires_both_explicit_confirmations_before_any_runtime_work(monkeypatch):
    monkeypatch.setattr("sys.argv", [str(SCRIPT_PATH), "--write", "--model-path", "C:/model"])
    with pytest.raises(pilot.GateBlocked, match="expected-spec-id"):
        pilot.main()


def test_selection_fingerprint_is_content_free_but_changes_with_hash_or_geometry():
    vector = pilot.np.zeros(384, dtype=pilot.np.float32)
    chunk = pilot.TextChunk(0, 0, 1, "fixture text")
    first = pilot.EmbeddedRecord(
        pilot.SelectedRecord("00000000-0000-0000-0000-000000000001", "source-a", 1, "fixture text"),
        (chunk,), vector, "a" * 64, 0.01,
    )
    changed = pilot.EmbeddedRecord(first.selected, (chunk,), vector, "b" * 64, 0.01)
    first_entries = pilot.selection_entries_from_embedded((first,))
    changed_entries = pilot.selection_entries_from_embedded((changed,))
    assert pilot.pilot_selection_sha256(first_entries) != pilot.pilot_selection_sha256(changed_entries)
    assert "fixture text" not in pilot.pilot_selection_sha256(first_entries)


def test_selection_fingerprint_mismatch_stops_before_a_write_connection(monkeypatch):
    prepared = SimpleNamespace(
        spec=SimpleNamespace(embedding_spec_id=pilot.EXPECTED_EMBEDDING_SPEC_ID),
        selection_sha256="b" * 64,
    )
    monkeypatch.setattr(pilot, "prepare_canonical_pilot", lambda *_args, **_kwargs: ({}, prepared))
    monkeypatch.setattr(pilot, "open_canonical_write", lambda: pytest.fail("must not open a write connection"))
    with pytest.raises(pilot.GateBlocked, match="expected-selection"):
        pilot.run_write("unused", pilot.EXPECTED_EMBEDDING_SPEC_ID, "a" * 64)


def test_slice_b_plan_requires_single_transaction_and_rollback_guard():
    plan = " ".join(pilot.slice_b_transaction_plan()).lower()
    assert "one postgresql transaction" in plan
    assert "advisory lock" in plan
    assert "rollback" in plan
    assert "<=1e-6" in plan


def disposable_connection():
    dsn = os.getenv("ALC_SEMANTIC_01C_DISPOSABLE_DSN")
    if not dsn:
        pytest.skip("ALC_SEMANTIC_01C_DISPOSABLE_DSN is required for disposable PostgreSQL proof")
    return psycopg2.connect(dsn)


def disposable_prepared_pilot():
    model_path = os.getenv("ALC_SEMANTIC_MODEL_PATH")
    if not model_path:
        pytest.skip("ALC_SEMANTIC_MODEL_PATH is required for disposable PostgreSQL proof")
    connection = disposable_connection()
    records = (
        ("00000000-0000-0000-0000-000000000401", "fixture-a", "short synthetic fixture"),
        ("00000000-0000-0000-0000-000000000402", "fixture-a", " ".join(["bounded synthetic tokenizer window"] * 60)),
        ("00000000-0000-0000-0000-000000000403", "fixture-b", "another synthetic fixture"),
        ("00000000-0000-0000-0000-000000000404", "fixture-b", " ".join(["second bounded tokenizer window"] * 40)),
    )
    try:
        with connection.cursor() as cursor:
            for record_id, source, text in records:
                cursor.execute(
                    """
                    INSERT INTO public.core_records (
                        id, schema_version, type, source, source_id, timestamp, content, provenance
                    ) VALUES (%s, '1.1.0', 'observation', %s, %s, '2026-01-01T00:00:00+00'::timestamptz,
                              %s::jsonb, '{"origin_system":"synthetic"}'::jsonb)
                    """,
                    (record_id, source, f"fixture:{record_id}", json.dumps({"normalized_text": text})),
                )
        connection.commit()
    finally:
        connection.close()
    return disposable_prepared_from_current_core()


def disposable_prepared_from_current_core():
    model_path = os.getenv("ALC_SEMANTIC_MODEL_PATH")
    if not model_path:
        pytest.skip("ALC_SEMANTIC_MODEL_PATH is required for disposable PostgreSQL proof")
    connection = disposable_connection()
    try:
        with connection.cursor() as cursor:
            selected = pilot.select_bounded_records(cursor)
    finally:
        connection.rollback()
        connection.close()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    return pilot.prepare_pilot(pilot.LocalE5Encoder(model_path), selected)


def semantic_counts(connection):
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM public.embedding_specs")
        specs = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM public.core_record_embeddings")
        chunks = cursor.fetchone()[0]
    return specs, chunks


def insert_synthetic_core_record(connection, record_id, source, text):
    with connection.cursor() as cursor:
        cursor.execute(
            """
            INSERT INTO public.core_records (
                id, schema_version, type, source, source_id, timestamp, content, provenance
            ) VALUES (%s, '1.1.0', 'observation', %s, %s, '2026-01-01T00:00:00+00'::timestamptz,
                      %s::jsonb, '{"origin_system":"synthetic"}'::jsonb)
            """,
            (record_id, source, f"fixture:{record_id}", json.dumps({"normalized_text": text})),
        )


def test_disposable_write_transaction_handles_failure_rerun_and_adversarial_concurrency():
    prepared = disposable_prepared_pilot()

    # C1: an append-only Core insert before the pilot locks must invalidate the
    # stale in-memory fingerprint and leave semantic storage empty.
    connection = disposable_connection()
    try:
        insert_synthetic_core_record(
            connection, "00000000-0000-0000-0000-000000000405", "fixture-a",
            "new synthetic record changes the deterministic selection",
        )
        connection.commit()
        with pytest.raises(pilot.GateBlocked, match="selection fingerprint"):
            pilot.execute_pilot_write(connection, prepared, prepared.selection_sha256)
        connection.rollback()
        assert semantic_counts(connection) == (0, 0)
    finally:
        connection.close()

    prepared = disposable_prepared_from_current_core()
    expected_chunks = sum(len(item.chunks) for item in prepared.embedded)

    for failure_at in ("before_spec", "after_spec", "after_chunks"):
        connection = disposable_connection()
        try:
            with pytest.raises(pilot.InjectedFailure):
                pilot.execute_pilot_write(
                    connection, prepared, prepared.selection_sha256, failure_at=failure_at
                )
            connection.rollback()
            assert semantic_counts(connection) == (0, 0)
        finally:
            connection.close()

    connection = disposable_connection()
    try:
        first = pilot.execute_pilot_write(connection, prepared, prepared.selection_sha256)
        connection.commit()
        assert first == {"spec_inserted": 1, "chunk_inserted": expected_chunks, "logical_rerun_inserted": 0}
        assert semantic_counts(connection) == (1, expected_chunks)
        with connection.cursor() as cursor:
            pilot.validate_stored_pilot(cursor, prepared)

        rerun = pilot.execute_pilot_write(
            connection, prepared, prepared.selection_sha256, allow_rerun=True
        )
        connection.commit()
        assert rerun == {"spec_inserted": 0, "chunk_inserted": 0, "logical_rerun_inserted": 0}
        assert semantic_counts(connection) == (1, expected_chunks)
    finally:
        connection.close()

    # C3: another spec committed before pilot locks is observed after locking
    # and cannot be reconciled as a valid first-pilot state.
    other_spec = replace(prepared.spec, model_revision=prepared.spec.model_revision + "-other")
    connection = disposable_connection()
    try:
        assert pilot.DerivedEmbeddingRepository(connection).persist_spec(other_spec)
        connection.commit()
        with pytest.raises(pilot.GateBlocked, match="unexpected embedding spec"):
            pilot.execute_pilot_write(
                connection, prepared, prepared.selection_sha256, allow_rerun=True
            )
        connection.rollback()
        assert semantic_counts(connection) == (2, expected_chunks)
    finally:
        connection.close()

    # C4: cross-spec INSERT waits on the pilot's SHARE ROW EXCLUSIVE locks.
    held = disposable_connection()
    writer = disposable_connection()
    try:
        with held.cursor() as cursor:
            pilot.acquire_pilot_locks(cursor, prepared.spec.embedding_spec_id)
        with writer.cursor() as cursor:
            cursor.execute("SET lock_timeout = '250ms'")
        blocked_spec = replace(prepared.spec, model_revision=prepared.spec.model_revision + "-blocked")
        with pytest.raises(psycopg2.OperationalError):
            pilot.DerivedEmbeddingRepository(writer).persist_spec(blocked_spec)
        writer.rollback()
    finally:
        held.rollback()
        writer.close()
        held.close()

    # C2: Core INSERT likewise cannot complete while SHARE is held, then does
    # commit after the pilot transaction releases its locks.
    held = disposable_connection()
    writer = disposable_connection()
    try:
        with held.cursor() as cursor:
            pilot.acquire_pilot_locks(cursor, prepared.spec.embedding_spec_id)
        with writer.cursor() as cursor:
            cursor.execute("SET lock_timeout = '250ms'")
        with pytest.raises(psycopg2.OperationalError):
            insert_synthetic_core_record(
                writer, "00000000-0000-0000-0000-000000000406", "fixture-b",
                "writer waits while pilot holds the Core SHARE lock",
            )
        writer.rollback()
        held.rollback()
        insert_synthetic_core_record(
            writer, "00000000-0000-0000-0000-000000000406", "fixture-b",
            "writer commits after pilot releases the Core SHARE lock",
        )
        writer.commit()
    finally:
        writer.close()
        held.close()
