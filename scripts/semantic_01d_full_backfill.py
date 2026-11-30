"""Resumable, bounded SEMANTIC-01D derived-embedding backfill runner.

The default is a canonical PostgreSQL read-only preflight.  ``--write`` is an
explicit operational path, but is intentionally not invoked by this Slice A.
It never creates a spec or mutates Core; it writes only verified missing chunks
for the already-published canonical spec, one complete CoreRecord at a time.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Iterator, Sequence

import numpy as np
import psycopg2
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.query.semantic_record_reader import COMPATIBLE_EMBEDDING_SPEC_IDS
from src.semantic.embedding import (
    CHUNKING_ALGORITHM_VERSION,
    EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256,
    LocalE5Encoder,
    TextChunk,
    normalized_text_sha256,
    vector_literal,
)


CANONICAL_EMBEDDING_SPEC_ID = "bbb4dcab20c43c6e4d87b2a50b4224831da314f336b3ae28bfbae1311d1c33b2"
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
RECORDS_PER_BATCH = 8
# A CoreRecord is the smallest atomic write unit.  This limit prevents one
# malformed record from defeating the runner's bounded-memory guarantee.
MAX_CHUNKS_PER_RECORD = 4096
VECTOR_MAX_ABS_DELTA = 1e-6


class GateBlocked(RuntimeError):
    """A frozen identity, source snapshot, or derived-state invariant failed."""


class InjectedFailure(RuntimeError):
    """Test-only transaction failure point."""


@dataclass(frozen=True)
class CoreTextRecord:
    record_id: str
    source: str
    normalized_text: str


@dataclass(frozen=True)
class ExistingChunk:
    chunk_index: int
    normalized_text_sha256: str
    token_start: int
    token_end: int
    dimension: int
    vector_literal: str


@dataclass(frozen=True)
class SnapshotEntry:
    record_id: str
    source: str
    normalized_text_sha256: str
    chunk_count: int


@dataclass(frozen=True)
class TargetSnapshot:
    entries: tuple[SnapshotEntry, ...]
    structurally_complete_entries: tuple[SnapshotEntry, ...]
    fingerprint: str
    structurally_complete_records: int
    missing_records: int
    partial_records: int
    inconsistent_records: int


@dataclass(frozen=True)
class VerificationResult:
    verified_records: int
    physical_fingerprint: str


def canonical_field(name: str, value: str) -> str:
    return f"{name}:{len(value.encode('utf-8'))}:{value}\n"


def target_fingerprint(entries: Sequence[SnapshotEntry]) -> str:
    """Content-free identity of the missing set, stable in explicit id order."""
    payload = [
        "alc.semantic-01d-target-snapshot/v1\n",
        canonical_field("record_count", str(len(entries))),
    ]
    for ordinal, entry in enumerate(entries):
        payload.extend((
            canonical_field("ordinal", str(ordinal)),
            canonical_field("core_record_id", entry.record_id),
            canonical_field("source", entry.source),
            canonical_field("normalized_text_sha256", entry.normalized_text_sha256),
            canonical_field("chunk_count", str(entry.chunk_count)),
        ))
    return hashlib.sha256("".join(payload).encode("utf-8")).hexdigest()


def physical_semantic_fingerprint(cursor: Any, spec_id: str) -> str:
    """Stream an ephemeral generation fingerprint for one immutable spec only.

    ``xmin`` is not identity, provenance, or persisted state.  It detects only
    physical replacement/removal/addition after semantic verification in this
    process.  No vectors or corpus text are read into the hash.
    """
    cursor.execute(
        """
        SELECT embedding_spec_id, core_record_id::text, chunk_index, xmin::text
          FROM public.core_record_embeddings
         WHERE embedding_spec_id = %s
         ORDER BY core_record_id ASC, chunk_index ASC
        """,
        (spec_id,),
    )
    digest = hashlib.sha256(b"alc.semantic-01d-physical-state/v1\n")
    row_count = 0
    while True:
        rows = cursor.fetchmany(RECORDS_PER_BATCH)
        if not rows:
            break
        for embedding_spec_id, record_id, chunk_index, xmin in rows:
            digest.update(canonical_field("embedding_spec_id", embedding_spec_id).encode("utf-8"))
            digest.update(canonical_field("core_record_id", record_id).encode("utf-8"))
            digest.update(canonical_field("chunk_index", str(chunk_index)).encode("utf-8"))
            digest.update(canonical_field("xmin", str(xmin)).encode("utf-8"))
            row_count += 1
    digest.update(canonical_field("row_count", str(row_count)).encode("utf-8"))
    return digest.hexdigest()


def local_connection_parameters() -> dict[str, str]:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    host = os.getenv("POSTGRES_HOST", "localhost")
    if host.lower() not in LOCAL_HOSTS:
        raise GateBlocked("canonical PostgreSQL endpoint is not configured as local")
    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise GateBlocked("POSTGRES_PASSWORD must be explicitly configured")
    return {
        "host": host,
        "port": os.getenv("POSTGRES_PORT", "5432"),
        "dbname": os.getenv("POSTGRES_DB", "alc_core"),
        "user": os.getenv("POSTGRES_USER", "alc_admin"),
        "password": password,
        "options": "-c default_transaction_read_only=on",
    }


def open_canonical_readonly() -> Any:
    try:
        connection = psycopg2.connect(**local_connection_parameters())
    except psycopg2.OperationalError as error:
        raise GateBlocked("canonical PostgreSQL read-only connection failed") from error
    connection.set_session(readonly=True, autocommit=False)
    return connection


def open_canonical_verification() -> Any:
    """Own the one MVCC snapshot used to establish semantic trust.

    This is deliberately separate from generic read-only connections: the
    session settings are established before any SQL and the caller receives a
    fresh runner-owned connection, never an arbitrary active transaction.
    """
    try:
        connection = psycopg2.connect(**local_connection_parameters())
        connection.set_session(
            readonly=True,
            isolation_level="REPEATABLE READ",
            autocommit=False,
        )
    except (psycopg2.Error, ValueError) as error:
        raise GateBlocked("cannot establish read-only repeatable-read verification session") from error
    return connection


def open_canonical_write() -> Any:
    parameters = local_connection_parameters()
    parameters.pop("options")
    try:
        connection = psycopg2.connect(**parameters)
    except psycopg2.OperationalError as error:
        raise GateBlocked("canonical PostgreSQL write connection failed") from error
    connection.set_session(readonly=False, autocommit=False)
    return connection


def scalar(cursor: Any, sql: str, params: Sequence[Any] = ()) -> Any:
    cursor.execute(sql, params)
    row = cursor.fetchone()
    if row is None:
        raise GateBlocked("expected scalar query returned no row")
    return row[0]


def require_flyway_v4(cursor: Any) -> None:
    failed = scalar(cursor, "SELECT COUNT(*) FROM public.flyway_schema_history WHERE NOT success")
    cursor.execute("SELECT version FROM public.flyway_schema_history WHERE success AND version IS NOT NULL")
    versions = {str(row[0]) for row in cursor.fetchall()}
    if failed != 0 or not {"1", "2", "3", "4"}.issubset(versions):
        raise GateBlocked("Flyway effective V4 with no failed migrations is required")


def require_exact_spec(cursor: Any, spec: Any) -> None:
    values = spec.database_values()
    columns = tuple(values)
    cursor.execute(
        f"SELECT {', '.join(columns)} FROM public.embedding_specs WHERE embedding_spec_id = %s",
        (spec.embedding_spec_id,),
    )
    row = cursor.fetchone()
    if row is None:
        raise GateBlocked("published canonical embedding spec is absent; runner may not create it")
    if dict(zip(columns, row, strict=True)) != values:
        raise GateBlocked("published canonical embedding spec diverges from frozen payload")


def require_canonical_encoder(encoder: LocalE5Encoder) -> Any:
    if encoder.artifact_manifest_sha256 != EXPECTED_MODEL_ARTIFACT_MANIFEST_SHA256:
        raise GateBlocked("local model artifact manifest diverges from canonical baseline")
    spec = encoder.build_spec()
    if spec.embedding_spec_id not in COMPATIBLE_EMBEDDING_SPEC_IDS:
        raise GateBlocked("runtime-derived embedding spec does not match canonical baseline")
    if spec.chunking_algorithm_version != CHUNKING_ALGORITHM_VERSION:
        raise GateBlocked("runtime chunking algorithm diverges from canonical baseline")
    return spec


def geometry_for(encoder: LocalE5Encoder, normalized_text: str) -> tuple[TextChunk, ...]:
    chunks = tuple(encoder.chunk_text(normalized_text))
    if not chunks:
        raise GateBlocked("eligible nonempty normalized_text produced zero chunks")
    if len(chunks) > MAX_CHUNKS_PER_RECORD:
        raise GateBlocked("CoreRecord exceeds MAX_CHUNKS_PER_RECORD bounded-memory limit")
    expected = tuple((index, chunk.token_start, chunk.token_end) for index, chunk in enumerate(chunks))
    actual = tuple((chunk.chunk_index, chunk.token_start, chunk.token_end) for chunk in chunks)
    if actual != expected:
        raise GateBlocked("encoder chunk geometry is not contiguous and deterministic")
    return chunks


def valid_vector(literal: str, dimension: int) -> bool:
    if dimension != 384:
        return False
    vector = np.fromstring(literal.strip("[]"), sep=",", dtype=np.float32)
    return (
        vector.shape == (dimension,)
        and bool(np.isfinite(vector).all())
        and bool(np.isclose(np.linalg.norm(vector), 1.0, atol=1e-5, rtol=0))
    )


def classify_existing_rows(
    *, text_hash: str, chunks: Sequence[TextChunk], existing: Sequence[ExistingChunk]
) -> str:
    """Classify structure only; this function never verifies semantic values."""
    if not existing:
        return "missing"
    expected = {(chunk.chunk_index, chunk.token_start, chunk.token_end) for chunk in chunks}
    actual_geometry = {(row.chunk_index, row.token_start, row.token_end) for row in existing}
    indexes = [row.chunk_index for row in existing]
    rows_well_formed = all(
        row.normalized_text_sha256 == text_hash and valid_vector(row.vector_literal, row.dimension)
        for row in existing
    )
    if not rows_well_formed or len(indexes) != len(set(indexes)) or not actual_geometry.issubset(expected):
        return "inconsistent"
    if actual_geometry == expected and len(existing) == len(expected):
        return "structurally_complete_unverified"
    return "partial"


def persisted_vectors(existing: Sequence[ExistingChunk], expected_chunk_count: int) -> np.ndarray:
    """Decode ordered pgvector literals only after structural validation."""
    if len(existing) != expected_chunk_count:
        raise GateBlocked("persisted vector count diverges from expected chunk count")
    if [row.chunk_index for row in existing] != list(range(expected_chunk_count)):
        raise GateBlocked("persisted vector chunk ordering diverges from expected order")
    vectors = np.asarray(
        [np.fromstring(row.vector_literal.strip("[]"), sep=",", dtype=np.float32) for row in existing],
        dtype=np.float32,
    )
    if vectors.shape != (expected_chunk_count, 384) or not np.isfinite(vectors).all():
        raise GateBlocked("persisted vector shape or finiteness diverges")
    return vectors


def verify_regenerated_vectors(
    *, encoder: LocalE5Encoder, chunks: Sequence[TextChunk], existing: Sequence[ExistingChunk]
) -> float:
    """Promote structural rows only by exact canonical vector regeneration."""
    expected = encoder.encode_passages([chunk.text for chunk in chunks])
    if expected.dtype != np.float32 or expected.shape != (len(chunks), 384):
        raise GateBlocked("regenerated vector shape or dtype diverges from canonical baseline")
    if not np.isfinite(expected).all():
        raise GateBlocked("regenerated vectors contain non-finite values")
    stored = persisted_vectors(existing, len(chunks))
    max_abs_delta = float(np.max(np.abs(expected - stored)))
    if not np.allclose(expected, stored, atol=VECTOR_MAX_ABS_DELTA, rtol=0):
        raise GateBlocked("persisted vector diverges from canonical regeneration")
    return max_abs_delta


def fetch_existing(cursor: Any, record_id: str, spec_id: str) -> list[ExistingChunk]:
    cursor.execute(
        """
        SELECT chunk_index, normalized_text_sha256, token_start, token_end,
               vector_dims(embedding), embedding::text
          FROM public.core_record_embeddings
         WHERE core_record_id = %s AND embedding_spec_id = %s
         ORDER BY chunk_index
        """,
        (record_id, spec_id),
    )
    return [ExistingChunk(*row) for row in cursor.fetchall()]


def iter_eligible_records(cursor: Any) -> Iterator[CoreTextRecord]:
    cursor.execute(
        """
        SELECT id::text, source, content ->> 'normalized_text'
          FROM public.core_records
         WHERE jsonb_typeof(content -> 'normalized_text') = 'string'
           AND content ->> 'normalized_text' <> ''
         ORDER BY id
        """
    )
    while True:
        rows = cursor.fetchmany(RECORDS_PER_BATCH)
        if not rows:
            return
        yield from (CoreTextRecord(*row) for row in rows)


def build_target_snapshot(connection: Any, encoder: LocalE5Encoder, spec_id: str) -> TargetSnapshot:
    """Stream Core text and retain only content-free metadata for missing records."""
    counts: Counter[str] = Counter()
    entries: list[SnapshotEntry] = []
    structural_entries: list[SnapshotEntry] = []
    with connection.cursor() as selection, connection.cursor() as inspection:
        for record in iter_eligible_records(selection):
            chunks = geometry_for(encoder, record.normalized_text)
            text_hash = normalized_text_sha256(record.normalized_text)
            existing_for_spec = fetch_existing(inspection, record.record_id, spec_id)
            if not existing_for_spec and spec_id in COMPATIBLE_EMBEDDING_SPEC_IDS:
                covered_by_other = False
                for other_spec_id in COMPATIBLE_EMBEDDING_SPEC_IDS:
                    if other_spec_id == spec_id:
                        continue
                    other_rows = fetch_existing(inspection, record.record_id, other_spec_id)
                    if other_rows and classify_existing_rows(
                        text_hash=text_hash,
                        chunks=chunks,
                        existing=other_rows,
                    ) == "structurally_complete_unverified":
                        covered_by_other = True
                        break
                if covered_by_other:
                    counts["covered_by_compatible_spec"] = counts.get("covered_by_compatible_spec", 0) + 1
                    continue
            state = classify_existing_rows(
                text_hash=text_hash,
                chunks=chunks,
                existing=existing_for_spec,
            )
            counts[state] += 1
            entry = SnapshotEntry(record.record_id, record.source, text_hash, len(chunks))
            if state == "missing":
                entries.append(entry)
            elif state == "structurally_complete_unverified":
                structural_entries.append(entry)
    frozen = tuple(entries)
    return TargetSnapshot(
        entries=frozen,
        structurally_complete_entries=tuple(structural_entries),
        fingerprint=target_fingerprint(frozen),
        structurally_complete_records=counts["structurally_complete_unverified"],
        missing_records=counts["missing"],
        partial_records=counts["partial"],
        inconsistent_records=counts["inconsistent"],
    )


def preflight(connection: Any, encoder: LocalE5Encoder, spec: Any) -> dict[str, Any]:
    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT current_setting('transaction_read_only'), current_database(), inet_server_port()"
        )
        endpoint = cursor.fetchone()
        if endpoint is None:
            raise GateBlocked("preflight endpoint query returned no row")
        if endpoint[0] != "on":
            raise GateBlocked("preflight session is not explicitly read-only")
        require_flyway_v4(cursor)
        require_exact_spec(cursor, spec)
        core_count = scalar(cursor, "SELECT COUNT(*) FROM public.core_records")
        semantic_rows = scalar(cursor, "SELECT COUNT(*) FROM public.core_record_embeddings")
        spec_count = scalar(cursor, "SELECT COUNT(*) FROM public.embedding_specs")
    snapshot = build_target_snapshot(connection, encoder, spec.embedding_spec_id)
    return {
        "endpoint": {"configured_host": local_connection_parameters()["host"], "database": endpoint[1], "server_port": endpoint[2]},
        "core_records": core_count,
        "embedding_specs": spec_count,
        "semantic_rows": semantic_rows,
        "target_snapshot": {
            "fingerprint": snapshot.fingerprint,
            "missing_records": snapshot.missing_records,
            "structurally_complete_unverified_records": snapshot.structurally_complete_records,
            "partial_records": snapshot.partial_records,
            "inconsistent_records": snapshot.inconsistent_records,
        },
        "safe_to_write": snapshot.partial_records == 0 and snapshot.inconsistent_records == 0,
        "_snapshot": snapshot,
    }


def split_batches(entries: Sequence[SnapshotEntry]) -> Iterator[tuple[SnapshotEntry, ...]]:
    for offset in range(0, len(entries), RECORDS_PER_BATCH):
        yield tuple(entries[offset:offset + RECORDS_PER_BATCH])


def fetch_frozen_batch(cursor: Any, entries: Sequence[SnapshotEntry], *, lock: bool) -> list[CoreTextRecord]:
    ids = [entry.record_id for entry in entries]
    suffix = " FOR KEY SHARE" if lock else ""
    cursor.execute(
        """
        SELECT id::text, source, content ->> 'normalized_text'
          FROM public.core_records
         WHERE id::text = ANY(%s)
           AND jsonb_typeof(content -> 'normalized_text') = 'string'
           AND content ->> 'normalized_text' <> ''
         ORDER BY id
        """ + suffix,
        (ids,),
    )
    records = [CoreTextRecord(*row) for row in cursor.fetchall()]
    if len(records) != len(entries):
        raise GateBlocked("frozen CoreRecord is absent before semantic processing")
    expected = {entry.record_id: entry for entry in entries}
    for record in records:
        entry = expected.get(record.record_id)
        if entry is None or entry.source != record.source:
            raise GateBlocked("frozen CoreRecord identity diverges before semantic processing")
        # The actual geometry is checked by the encoder caller.  This local
        # hash check deliberately exposes no text in errors or reports.
        if normalized_text_sha256(record.normalized_text) != entry.normalized_text_sha256:
            raise GateBlocked("frozen CoreRecord normalized_text hash diverges")
        if not record.normalized_text:
            raise GateBlocked("frozen CoreRecord normalized_text is no longer eligible")
    return records


def prepare_batch(encoder: LocalE5Encoder, records: Sequence[CoreTextRecord]) -> dict[str, tuple[tuple[TextChunk, ...], np.ndarray, str]]:
    prepared: dict[str, tuple[tuple[TextChunk, ...], np.ndarray, str]] = {}
    for record in records:
        chunks = geometry_for(encoder, record.normalized_text)
        vectors = encoder.encode_passages([chunk.text for chunk in chunks])
        if vectors.dtype != np.float32 or vectors.shape != (len(chunks), 384):
            raise GateBlocked("embedding output is not float32 with canonical dimension")
        if not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5, rtol=0):
            raise GateBlocked("embedding output is non-finite or not L2-normalized")
        prepared[record.record_id] = (chunks, vectors, normalized_text_sha256(record.normalized_text))
    return prepared


def acquire_batch_lock(cursor: Any, spec_id: str) -> None:
    # Batch lock order is fixed: (1) per-spec advisory, (2) semantic table
    # SHARE, (3) CoreRecord FOR KEY SHARE in fetch_frozen_batch().  SHARE is
    # held only for this transaction and blocks external semantic DML while
    # allowing the owner transaction's INSERTs and concurrent SELECTs.
    cursor.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (f"alc.semantic-01d:{spec_id}",),
    )
    cursor.execute("LOCK TABLE public.core_record_embeddings IN SHARE MODE")


def persist_record(cursor: Any, record_id: str, spec_id: str, chunks: Sequence[TextChunk], vectors: np.ndarray, text_hash: str) -> None:
    for chunk, vector in zip(chunks, vectors, strict=True):
        cursor.execute(
            """
            INSERT INTO public.core_record_embeddings (
                core_record_id, embedding_spec_id, chunk_index, token_start,
                token_end, normalized_text_sha256, embedding
            ) VALUES (%s, %s, %s, %s, %s, %s, %s::vector)
            """,
            (record_id, spec_id, chunk.chunk_index, chunk.token_start, chunk.token_end, text_hash, vector_literal(vector)),
        )
        if cursor.rowcount != 1:
            raise GateBlocked("semantic INSERT did not write exactly one expected chunk")


def execute_batch(
    connection: Any, encoder: LocalE5Encoder, spec: Any, entries: Sequence[SnapshotEntry],
    prepared: dict[str, tuple[tuple[TextChunk, ...], np.ndarray, str]], *,
    trusted_physical_fingerprint: str, failure_after_records: int | None = None,
) -> dict[str, Any]:
    """Write a short transaction.  The caller commits only after this returns."""
    inserted_records = 0
    inserted_chunks = 0
    with connection.cursor() as cursor:
        acquire_batch_lock(cursor, spec.embedding_spec_id)
        require_exact_spec(cursor, spec)
        if physical_semantic_fingerprint(cursor, spec.embedding_spec_id) != trusted_physical_fingerprint:
            raise GateBlocked("semantic physical state diverges since verification")
        current = fetch_frozen_batch(cursor, entries, lock=True)
        for record in current:
            chunks, vectors, text_hash = prepared[record.record_id]
            expected = next(entry for entry in entries if entry.record_id == record.record_id)
            regenerated = geometry_for(encoder, record.normalized_text)
            if (text_hash != expected.normalized_text_sha256 or len(regenerated) != expected.chunk_count
                    or tuple((chunk.chunk_index, chunk.token_start, chunk.token_end) for chunk in regenerated)
                    != tuple((chunk.chunk_index, chunk.token_start, chunk.token_end) for chunk in chunks)):
                raise GateBlocked("frozen CoreRecord hash or geometry diverges before batch INSERT")
            state = classify_existing_rows(
                text_hash=text_hash, chunks=chunks,
                existing=fetch_existing(cursor, record.record_id, spec.embedding_spec_id),
            )
            if state == "structurally_complete_unverified":
                # The current batch vectors were regenerated immediately before
                # this transaction; still compare before trusting an existing row.
                verify_regenerated_vectors(
                    encoder=encoder,
                    chunks=chunks,
                    existing=fetch_existing(cursor, record.record_id, spec.embedding_spec_id),
                )
                continue
            if state != "missing":
                raise GateBlocked("partial or inconsistent derived state detected; refusing recovery write")
            persist_record(cursor, record.record_id, spec.embedding_spec_id, chunks, vectors, text_hash)
            verified = classify_existing_rows(
                text_hash=text_hash, chunks=chunks,
                existing=fetch_existing(cursor, record.record_id, spec.embedding_spec_id),
            )
            if verified != "structurally_complete_unverified":
                raise GateBlocked("batch record did not become completely derived")
            inserted_records += 1
            inserted_chunks += len(chunks)
            if failure_after_records == inserted_records:
                raise InjectedFailure("injected before batch commit")
        candidate_physical_fingerprint = physical_semantic_fingerprint(cursor, spec.embedding_spec_id)
    return {
        "records": inserted_records,
        "chunks": inserted_chunks,
        "candidate_physical_fingerprint": candidate_physical_fingerprint,
    }


def read_batch_for_inference(entries: Sequence[SnapshotEntry]) -> list[CoreTextRecord]:
    connection = open_canonical_readonly()
    try:
        with connection.cursor() as cursor:
            return fetch_frozen_batch(cursor, entries, lock=False)
    finally:
        connection.rollback()
        connection.close()


def verify_preexisting_complete(
    encoder: LocalE5Encoder, spec: Any, entries: Sequence[SnapshotEntry]
) -> VerificationResult:
    """Read-only, bounded verification required before this run writes anything."""
    verified_records = 0
    connection = open_canonical_verification()
    try:
        with connection.cursor() as cursor:
            for batch in split_batches(entries):
                current = fetch_frozen_batch(cursor, batch, lock=False)
                expected_by_id = {entry.record_id: entry for entry in batch}
                for record in current:
                    entry = expected_by_id[record.record_id]
                    chunks = geometry_for(encoder, record.normalized_text)
                    if (normalized_text_sha256(record.normalized_text) != entry.normalized_text_sha256
                            or len(chunks) != entry.chunk_count):
                        raise GateBlocked("frozen structural CoreRecord diverges before vector verification")
                    existing = fetch_existing(cursor, record.record_id, spec.embedding_spec_id)
                    state = classify_existing_rows(
                        text_hash=entry.normalized_text_sha256, chunks=chunks, existing=existing,
                    )
                    if state != "structurally_complete_unverified":
                        raise GateBlocked("preexisting derivation changed before vector verification")
                    verify_regenerated_vectors(encoder=encoder, chunks=chunks, existing=existing)
                    verified_records += 1
            fingerprint = physical_semantic_fingerprint(cursor, spec.embedding_spec_id)
    finally:
        connection.rollback()
        connection.close()
    return VerificationResult(verified_records, fingerprint)


def run_dry_run(model_path: str | Path) -> dict[str, Any]:
    local_connection_parameters()
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    encoder = LocalE5Encoder(model_path)
    spec = require_canonical_encoder(encoder)
    connection = open_canonical_readonly()
    try:
        report = preflight(connection, encoder, spec)
    finally:
        connection.rollback()
        connection.close()
    report.pop("_snapshot")
    report.update({
        "mode": "dry-run",
        "canonical_embedding_spec_id": spec.embedding_spec_id,
        "model_artifact_manifest_sha256": encoder.artifact_manifest_sha256,
        "inference_performed": False,
        "semantic_writes": 0,
    })
    return report


def run_write(model_path: str | Path, expected_spec_id: str | None, expected_target_fingerprint: str | None) -> dict[str, Any]:
    local_connection_parameters()
    if expected_spec_id not in COMPATIBLE_EMBEDDING_SPEC_IDS:
        raise GateBlocked("--write requires the exact canonical --expected-spec-id")
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    encoder = LocalE5Encoder(model_path)
    spec = require_canonical_encoder(encoder)
    if expected_spec_id != spec.embedding_spec_id:
        raise GateBlocked("--expected-spec-id does not match runtime encoder spec")
    read_connection = open_canonical_readonly()
    try:
        report = preflight(read_connection, encoder, spec)
        snapshot = report.pop("_snapshot")
    finally:
        read_connection.rollback()
        read_connection.close()
    if not report["safe_to_write"]:
        raise GateBlocked("partial or inconsistent canonical derivations require independent review")
    if expected_target_fingerprint != snapshot.fingerprint:
        raise GateBlocked("--expected-target-fingerprint does not confirm the frozen missing target set")
    verification = verify_preexisting_complete(
        encoder, spec, snapshot.structurally_complete_entries,
    )
    trusted_physical_fingerprint = verification.physical_fingerprint
    write_connection = open_canonical_write()
    committed = {"records": 0, "chunks": 0, "batches": 0}
    try:
        for entries in split_batches(snapshot.entries):
            records = read_batch_for_inference(entries)
            prepared = prepare_batch(encoder, records)
            try:
                result = execute_batch(
                    write_connection, encoder, spec, entries, prepared,
                    trusted_physical_fingerprint=trusted_physical_fingerprint,
                )
                write_connection.commit()
            except Exception:
                write_connection.rollback()
                raise
            committed["records"] += result["records"]
            committed["chunks"] += result["chunks"]
            committed["batches"] += 1
            trusted_physical_fingerprint = result["candidate_physical_fingerprint"]
    finally:
        write_connection.close()
    report.update({
        "mode": "write",
        "write_result": committed,
        "target_fingerprint": snapshot.fingerprint,
        "verified_preexisting_records": verification.verified_records,
    })
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="default: read-only preflight")
    mode.add_argument("--write", action="store_true", help="explicit derived-table write path")
    parser.add_argument("--model-path", required=True, help="previously authenticated local pinned snapshot")
    parser.add_argument("--expected-spec-id", help="required exact canonical spec with --write")
    parser.add_argument("--expected-target-fingerprint", help="required content-free snapshot confirmation with --write")
    args = parser.parse_args()
    if args.write:
        report = run_write(args.model_path, args.expected_spec_id, args.expected_target_fingerprint)
    else:
        if args.expected_spec_id or args.expected_target_fingerprint:
            raise GateBlocked("write confirmations require explicit --write")
        report = run_dry_run(args.model_path)
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except GateBlocked as error:
        print(f"SEMANTIC_01D=BLOCKED: {error}", file=sys.stderr)
        raise SystemExit(2)
