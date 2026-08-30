"""Bounded, offline G-MVP-SEMANTIC-01C pilot runner.

Slice A deliberately has no PostgreSQL write path.  ``--write`` is an
explicit, fail-closed placeholder so a later, separately authorized Slice B
cannot be invoked by the dry-run default accidentally.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

import numpy as np
import psycopg2
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.semantic.embedding import (
    CHUNKING_ALGORITHM_VERSION,
    DerivedEmbeddingRepository,
    LocalE5Encoder,
    TextChunk,
    normalized_text_sha256,
    vector_literal,
)


EXPECTED_CORE_RECORDS = 7984
EXPECTED_EMBEDDING_SPEC_ID = "bbb4dcab20c43c6e4d87b2a50b4224831da314f336b3ae28bfbae1311d1c33b2"
EXPECTED_CANONICAL_PILOT_SELECTION_SHA256 = "ff29e232524536cf26c247f539c4e984eb6011b573d4e6d67b448b6563b3fe2c"
MAX_RECORDS = 32
MAX_PER_SOURCE = 16
MAX_PER_LENGTH_BAND = 4
MAX_TOTAL_CHUNKS = 256
LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class GateBlocked(RuntimeError):
    """A bounded-pilot precondition or invariant did not hold."""


@dataclass(frozen=True)
class SelectedRecord:
    record_id: str
    source: str
    length_band: int
    normalized_text: str


@dataclass(frozen=True)
class EmbeddedRecord:
    selected: SelectedRecord
    chunks: tuple[TextChunk, ...]
    vectors: np.ndarray
    normalized_text_sha256: str
    elapsed_seconds: float


@dataclass(frozen=True)
class PreparedPilot:
    """All derived material must exist before the write transaction begins."""

    spec: Any
    embedded: tuple[EmbeddedRecord, ...]
    selection_sha256: str
    selection_entries: tuple[tuple[str, str, str, int], ...]
    smoke_queries: tuple[tuple[str, np.ndarray], ...]
    encoder: LocalE5Encoder


class InjectedFailure(RuntimeError):
    """Test-only failure point used to prove transaction-wide rollback."""


def percentile(values: Sequence[float], fraction: float) -> float:
    if not values:
        raise ValueError("percentile requires at least one value")
    ordered = sorted(values)
    return ordered[math.ceil(fraction * len(ordered)) - 1]


def local_connection_parameters() -> dict[str, str]:
    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
    host = os.getenv("POSTGRES_HOST", "localhost")
    if host.lower() not in LOCAL_HOSTS:
        raise GateBlocked("canonical PostgreSQL endpoint is not configured as local")
    return {
        "host": host,
        "port": os.getenv("POSTGRES_PORT", "5432"),
        "dbname": os.getenv("POSTGRES_DB", "alc_core"),
        "user": os.getenv("POSTGRES_USER", "alc_admin"),
        "password": os.getenv("POSTGRES_PASSWORD", "14725852"),
        "options": "-c default_transaction_read_only=on",
    }


def open_canonical_readonly() -> Any:
    try:
        connection = psycopg2.connect(**local_connection_parameters())
    except psycopg2.OperationalError as error:
        raise GateBlocked("canonical PostgreSQL read-only connection failed") from error
    connection.set_session(readonly=True, autocommit=False)
    return connection


def scalar(cursor: Any, sql: str, params: Sequence[Any] = ()) -> Any:
    cursor.execute(sql, params)
    row = cursor.fetchone()
    if row is None:
        raise GateBlocked("expected scalar query returned no row")
    return row[0]


def rows(cursor: Any, sql: str, params: Sequence[Any] = ()) -> list[tuple[Any, ...]]:
    cursor.execute(sql, params)
    return list(cursor.fetchall())


def require_flyway_v4(cursor: Any) -> None:
    failed = scalar(cursor, "SELECT COUNT(*) FROM public.flyway_schema_history WHERE NOT success")
    successful = rows(
        cursor,
        "SELECT version FROM public.flyway_schema_history WHERE success AND version IS NOT NULL",
    )
    versions = {str(row[0]) for row in successful}
    if failed != 0 or not {"1", "2", "3", "4"}.issubset(versions) or "4" not in versions:
        raise GateBlocked("Flyway effective V4 with no failed migrations is required")


def collect_preflight(cursor: Any, *, allowed_existing_spec_id: str | None = None) -> dict[str, Any]:
    endpoint = rows(
        cursor,
        "SELECT inet_server_addr()::text, inet_server_port(), current_database(), current_setting('transaction_read_only')",
    )[0]
    # The configured client endpoint was already fail-closed to localhost in
    # local_connection_parameters().  inet_server_addr may be a Docker bridge
    # address even when that client endpoint is local.
    if endpoint[3] != "on":
        raise GateBlocked("canonical PostgreSQL session is not explicitly read-only")
    require_flyway_v4(cursor)

    total = scalar(cursor, "SELECT COUNT(*) FROM public.core_records")
    if total != EXPECTED_CORE_RECORDS:
        raise GateBlocked(f"core_records total expected {EXPECTED_CORE_RECORDS}, got {total}")
    spec_count = scalar(cursor, "SELECT COUNT(*) FROM public.embedding_specs")
    embedding_count = scalar(cursor, "SELECT COUNT(*) FROM public.core_record_embeddings")
    if spec_count != 0 or embedding_count != 0:
        if allowed_existing_spec_id is None:
            raise GateBlocked("canonical semantic tables are unexpectedly nonempty")
        existing_spec_ids = rows(cursor, "SELECT embedding_spec_id FROM public.embedding_specs ORDER BY embedding_spec_id")
        if [row[0] for row in existing_spec_ids] != [allowed_existing_spec_id]:
            raise GateBlocked("canonical semantic tables contain an unexpected embedding spec")

    by_source = rows(
        cursor,
        "SELECT source, COUNT(*) FROM public.core_records GROUP BY source ORDER BY source",
    )
    text_stats = rows(
        cursor,
        """
        SELECT source,
               COUNT(*) FILTER (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'),
               COUNT(*) FILTER (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'
                                  AND content ->> 'normalized_text' = ''),
               COUNT(*) FILTER (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'
                                  AND content ->> 'normalized_text' <> ''),
               min(octet_length(content ->> 'normalized_text')) FILTER
                   (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'),
               percentile_cont(0.5) WITHIN GROUP (ORDER BY octet_length(content ->> 'normalized_text'))
                   FILTER (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'),
               percentile_cont(0.95) WITHIN GROUP (ORDER BY octet_length(content ->> 'normalized_text'))
                   FILTER (WHERE jsonb_typeof(content -> 'normalized_text') = 'string'),
               max(octet_length(content ->> 'normalized_text')) FILTER
                   (WHERE jsonb_typeof(content -> 'normalized_text') = 'string')
          FROM public.core_records
         GROUP BY source
         ORDER BY source
        """,
    )
    return {
        "endpoint": {
            "configured_host": local_connection_parameters()["host"],
            "server_address": endpoint[0], "server_port": endpoint[1], "database": endpoint[2],
        },
        "transaction_read_only": endpoint[3],
        "core_records_total": total,
        "source_distribution": [{"source": source, "count": count} for source, count in by_source],
        "semantic_table_counts": {"embedding_specs": spec_count, "core_record_embeddings": embedding_count},
        "normalized_text_stats_by_source": [
            {
                "source": source, "string": string_count, "empty": empty_count,
                "nonempty": nonempty_count,
                "octet_length": {"min": minimum, "median": median, "p95": p95, "max": maximum},
            }
            for source, string_count, empty_count, nonempty_count, minimum, median, p95, maximum in text_stats
        ],
    }


SELECTION_SQL = """
WITH eligible AS (
    SELECT id, source, octet_length(content ->> 'normalized_text') AS text_octets
      FROM public.core_records
     WHERE jsonb_typeof(content -> 'normalized_text') = 'string'
       AND content ->> 'normalized_text' <> ''
), banded AS (
    SELECT id, source,
           ntile(4) OVER (PARTITION BY source ORDER BY text_octets, id) AS length_band
      FROM eligible
), per_band AS (
    SELECT id, source, length_band,
           row_number() OVER (PARTITION BY source, length_band ORDER BY id) AS band_ordinal
      FROM banded
), bounded AS (
    SELECT id, source, length_band, band_ordinal
      FROM per_band
     WHERE band_ordinal <= %s
), globally_bounded AS (
    SELECT id, source, length_band, band_ordinal,
           row_number() OVER (PARTITION BY source ORDER BY band_ordinal, length_band, id) AS source_ordinal
      FROM bounded
)
SELECT core_records.id::text, core_records.source, globally_bounded.length_band,
       core_records.content ->> 'normalized_text'
  FROM globally_bounded
  JOIN public.core_records ON core_records.id = globally_bounded.id
 WHERE globally_bounded.source_ordinal <= %s
 ORDER BY globally_bounded.band_ordinal, globally_bounded.source,
         globally_bounded.length_band, core_records.id
 LIMIT %s
"""


def select_bounded_records(cursor: Any) -> list[SelectedRecord]:
    selected = [SelectedRecord(*row) for row in rows(
        cursor, SELECTION_SQL, (MAX_PER_LENGTH_BAND, MAX_PER_SOURCE, MAX_RECORDS)
    )]
    if len(selected) > MAX_RECORDS:
        raise GateBlocked("selection exceeded MAX_RECORDS")
    per_source: dict[str, int] = {}
    per_band: dict[tuple[str, int], int] = {}
    for record in selected:
        per_source[record.source] = per_source.get(record.source, 0) + 1
        key = (record.source, record.length_band)
        per_band[key] = per_band.get(key, 0) + 1
    if any(count > MAX_PER_SOURCE for count in per_source.values()):
        raise GateBlocked("selection exceeded MAX_PER_SOURCE")
    if any(count > MAX_PER_LENGTH_BAND for count in per_band.values()):
        raise GateBlocked("selection exceeded MAX_PER_LENGTH_BAND")
    return selected


def selection_counts(selected: Iterable[SelectedRecord]) -> dict[str, Any]:
    by_source: dict[str, int] = {}
    by_band: dict[str, dict[str, int]] = {}
    for record in selected:
        by_source[record.source] = by_source.get(record.source, 0) + 1
        source_bands = by_band.setdefault(record.source, {})
        band = str(record.length_band)
        source_bands[band] = source_bands.get(band, 0) + 1
    return {"total_records": sum(by_source.values()), "by_source": by_source, "by_source_length_band": by_band}


def embed_records(encoder: LocalE5Encoder, selected: Sequence[SelectedRecord]) -> list[EmbeddedRecord]:
    embedded: list[EmbeddedRecord] = []
    total_chunks = 0
    for record in selected:
        started = time.perf_counter()
        text_hash = normalized_text_sha256(record.normalized_text)
        if len(text_hash) != 64 or any(character not in "0123456789abcdef" for character in text_hash):
            raise GateBlocked("normalized_text SHA-256 is malformed")
        chunks = tuple(encoder.chunk_text(record.normalized_text))
        total_chunks += len(chunks)
        if total_chunks > MAX_TOTAL_CHUNKS:
            raise GateBlocked(f"selected records exceed MAX_TOTAL_CHUNKS={MAX_TOTAL_CHUNKS}")
        vectors = encoder.encode_passages([chunk.text for chunk in chunks])
        if vectors.dtype != np.float32 or vectors.shape != (len(chunks), 384):
            raise GateBlocked("embedding output is not float32 with dimension 384")
        if not np.isfinite(vectors).all():
            raise GateBlocked("embedding output contains non-finite values")
        if len(vectors) and not np.allclose(np.linalg.norm(vectors, axis=1), 1.0, atol=1e-5, rtol=0):
            raise GateBlocked("embedding output is not L2-normalized")
        embedded.append(EmbeddedRecord(record, chunks, vectors, text_hash, time.perf_counter() - started))
    return embedded


def canonical_field(name: str, value: str) -> str:
    return f"{name}:{len(value.encode('utf-8'))}:{value}\n"


def selection_entries_from_embedded(embedded: Sequence[EmbeddedRecord]) -> tuple[tuple[str, str, str, int], ...]:
    return tuple(
        (item.selected.record_id, item.selected.source, item.normalized_text_sha256, len(item.chunks))
        for item in embedded
    )


def selection_entries_from_current_core(
    encoder: LocalE5Encoder, selected: Sequence[SelectedRecord]
) -> tuple[tuple[str, str, str, int], ...]:
    """Rebuild content-free selection metadata without performing inference."""
    return tuple(
        (record.record_id, record.source, normalized_text_sha256(record.normalized_text), len(encoder.chunk_text(record.normalized_text)))
        for record in selected
    )


def pilot_selection_sha256(entries: Sequence[tuple[str, str, str, int]]) -> str:
    """Freeze only identity and derived geometry, never source text."""
    payload = ["alc.semantic-01c-pilot-selection/v1\n", canonical_field("record_count", str(len(entries)))]
    for ordinal, (record_id, source, text_hash, chunk_count) in enumerate(entries):
        payload.extend((
            canonical_field("ordinal", str(ordinal)),
            canonical_field("core_record_id", record_id),
            canonical_field("source", source),
            canonical_field("normalized_text_sha256", text_hash),
            canonical_field("chunk_count", str(chunk_count)),
        ))
    return hashlib.sha256("".join(payload).encode("utf-8")).hexdigest()


def prepare_pilot(encoder: LocalE5Encoder, selected: Sequence[SelectedRecord]) -> PreparedPilot:
    spec = encoder.build_spec()
    if spec.embedding_spec_id != EXPECTED_EMBEDDING_SPEC_ID:
        raise GateBlocked("runtime-derived embedding spec does not match the frozen baseline")
    if spec.chunking_algorithm_version != CHUNKING_ALGORITHM_VERSION:
        raise GateBlocked("chunking algorithm diverges from the frozen baseline")
    embedded = tuple(embed_records(encoder, selected))
    queries = tuple(
        (item.selected.record_id, encoder.encode_query(item.chunks[0].text))
        for item in sorted(embedded, key=lambda value: value.selected.record_id) if item.chunks
    )[:5]
    entries = selection_entries_from_embedded(embedded)
    return PreparedPilot(spec, embedded, pilot_selection_sha256(entries), entries, queries, encoder)


def chunk_distribution(embedded: Sequence[EmbeddedRecord]) -> dict[str, Any]:
    counts = [len(record.chunks) for record in embedded]
    return {
        "total_chunks": sum(counts),
        "chunks_per_record": {
            "min": min(counts, default=0), "median": statistics.median(counts) if counts else 0,
            "p95": percentile(counts, 0.95) if counts else 0, "max": max(counts, default=0),
        },
    }


def retrieval_smoke(encoder: LocalE5Encoder, embedded: Sequence[EmbeddedRecord]) -> dict[str, Any]:
    candidates = [
        (item.selected.record_id, chunk.chunk_index, vector)
        for item in embedded for chunk, vector in zip(item.chunks, item.vectors, strict=True)
    ]
    queries = [item for item in sorted(embedded, key=lambda value: value.selected.record_id) if item.chunks][:5]
    ranks: list[int | None] = []
    for item in queries:
        query = encoder.encode_query(item.chunks[0].text)
        scored = sorted(
            ((float(np.dot(query, vector) / (np.linalg.norm(query) * np.linalg.norm(vector))), record_id, chunk_index)
             for record_id, chunk_index, vector in candidates),
            key=lambda value: (-value[0], value[1], value[2]),
        )[:5]
        ranks.append(next((index + 1 for index, (_, record_id, _) in enumerate(scored)
                           if record_id == item.selected.record_id), None))
    return {"query_records": len(queries), "self_record_top5_hits": sum(rank is not None for rank in ranks), "self_record_ranks": ranks}


def slice_b_transaction_plan() -> list[str]:
    return [
        "Generate and validate all selected-record chunks and vectors in memory before opening INSERT work.",
        "Open one PostgreSQL transaction and acquire a transaction-scoped pilot advisory lock.",
        "Insert exactly the frozen embedding spec and only the selected records' chunks.",
        "Before commit validate spec, selected-record scope, hashes, offsets, dimensions, zero logical-rerun inserts, vector agreement <=1e-6, and exact SQL retrieval smoke without an index.",
        "Rollback on every finding; commit only after every validation passes.",
        "After commit, perform a separate read-only readback; do not create HNSW or IVFFlat and do not delete valid pilot chunks.",
    ]


def read_canonical_selection(*, allow_existing_pilot: bool = False) -> tuple[dict[str, Any], list[SelectedRecord]]:
    connection = open_canonical_readonly()
    try:
        with connection.cursor() as cursor:
            preflight = collect_preflight(
                cursor,
                allowed_existing_spec_id=EXPECTED_EMBEDDING_SPEC_ID if allow_existing_pilot else None,
            )
            selected = select_bounded_records(cursor)
        return preflight, selected
    finally:
        connection.rollback()
        connection.close()


def open_canonical_write() -> Any:
    parameters = local_connection_parameters()
    parameters.pop("options")
    try:
        connection = psycopg2.connect(**parameters)
    except psycopg2.OperationalError as error:
        raise GateBlocked("canonical PostgreSQL write connection failed") from error
    connection.set_session(readonly=False, autocommit=False)
    return connection


def expected_chunk_rows(prepared: PreparedPilot) -> dict[tuple[str, int], tuple[str, int, int, np.ndarray]]:
    return {
        (item.selected.record_id, chunk.chunk_index): (
            item.normalized_text_sha256, chunk.token_start, chunk.token_end, vector,
        )
        for item in prepared.embedded for chunk, vector in zip(item.chunks, item.vectors, strict=True)
    }


def require_exact_spec(cursor: Any, spec: Any) -> bool:
    values = spec.database_values()
    columns = tuple(values)
    cursor.execute(
        f"SELECT {', '.join(columns)} FROM public.embedding_specs WHERE embedding_spec_id = %s",
        (spec.embedding_spec_id,),
    )
    row = cursor.fetchone()
    if row is None:
        return False
    actual = dict(zip(columns, row, strict=True))
    if actual != values:
        raise GateBlocked("existing embedding spec diverges from the frozen canonical payload")
    return True


def validate_stored_pilot(cursor: Any, prepared: PreparedPilot) -> None:
    if not require_exact_spec(cursor, prepared.spec):
        raise GateBlocked("canonical embedding spec is absent during in-transaction validation")
    expected = expected_chunk_rows(prepared)
    cursor.execute(
        """
        SELECT core_record_id::text, chunk_index, normalized_text_sha256,
               token_start, token_end, vector_dims(embedding), embedding::text
          FROM public.core_record_embeddings
         WHERE embedding_spec_id = %s
         ORDER BY core_record_id, chunk_index
        """,
        (prepared.spec.embedding_spec_id,),
    )
    actual_rows = cursor.fetchall()
    if len(actual_rows) != len(expected):
        raise GateBlocked("stored pilot chunk count diverges from the prepared selection")
    for record_id, chunk_index, text_hash, start, end, dimension, literal in actual_rows:
        expected_row = expected.get((record_id, chunk_index))
        if expected_row is None:
            raise GateBlocked("stored pilot contains a record or chunk outside the selection")
        expected_hash, expected_start, expected_end, expected_vector = expected_row
        if (text_hash, start, end, dimension) != (expected_hash, expected_start, expected_end, 384):
            raise GateBlocked("stored pilot hash, offsets, or dimension diverge")
        stored = np.fromstring(literal.strip("[]"), sep=",", dtype=np.float32)
        if stored.shape != (384,) or not np.isfinite(stored).all():
            raise GateBlocked("stored vector is malformed or non-finite")
        if np.max(np.abs(stored - expected_vector)) > 1e-6:
            raise GateBlocked("stored vector diverges from generated vector by more than 1e-6")

    cursor.execute("SELECT embedding_spec_id FROM public.embedding_specs ORDER BY embedding_spec_id")
    if [row[0] for row in cursor.fetchall()] != [prepared.spec.embedding_spec_id]:
        raise GateBlocked("a spec outside the bounded pilot was touched")
    cursor.execute("SELECT COUNT(*) FROM public.core_record_embeddings")
    if cursor.fetchone()[0] != len(expected):
        raise GateBlocked("a vector outside the bounded pilot was touched")

    for record_id, query in prepared.smoke_queries:
        cursor.execute(
            """
            SELECT core_record_id::text
              FROM public.core_record_embeddings
             WHERE embedding_spec_id = %s
             ORDER BY embedding <=> %s::vector, core_record_id, chunk_index
             LIMIT 5
            """,
            (prepared.spec.embedding_spec_id, vector_literal(query)),
        )
        if record_id not in [row[0] for row in cursor.fetchall()]:
            raise GateBlocked("exact SQL retrieval smoke did not return its selected CoreRecord")


def acquire_pilot_locks(cursor: Any, spec_id: str) -> None:
    """All pilot writers use this order to make cross-spec contention explicit."""
    cursor.execute(
        "SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
        (f"alc.semantic-01c-pilot:{spec_id}",),
    )
    cursor.execute("LOCK TABLE public.core_records IN SHARE MODE")
    cursor.execute("LOCK TABLE public.embedding_specs IN SHARE ROW EXCLUSIVE MODE")
    cursor.execute("LOCK TABLE public.core_record_embeddings IN SHARE ROW EXCLUSIVE MODE")


def revalidate_selection_inside_transaction(
    cursor: Any, prepared: PreparedPilot, expected_selection_sha256: str
) -> None:
    current_entries = selection_entries_from_current_core(prepared.encoder, select_bounded_records(cursor))
    current_fingerprint = pilot_selection_sha256(current_entries)
    if current_fingerprint != expected_selection_sha256:
        raise GateBlocked("current Core selection fingerprint diverges before semantic INSERT")
    if current_entries != prepared.selection_entries:
        raise GateBlocked("current Core selection metadata diverges from the in-memory pilot")


def execute_pilot_write(
    connection: Any,
    prepared: PreparedPilot,
    expected_selection_sha256: str,
    *,
    failure_at: str | None = None,
    allow_rerun: bool = False,
) -> dict[str, int]:
    """Execute but never commit the one bounded pilot transaction."""
    allowed_failures = {None, "before_spec", "after_spec", "after_chunks"}
    if failure_at not in allowed_failures:
        raise ValueError("unknown failure injection point")
    repository = DerivedEmbeddingRepository(connection)
    with connection.cursor() as cursor:
        acquire_pilot_locks(cursor, prepared.spec.embedding_spec_id)
        revalidate_selection_inside_transaction(cursor, prepared, expected_selection_sha256)
        cursor.execute("SELECT embedding_spec_id FROM public.embedding_specs ORDER BY embedding_spec_id")
        existing_spec_ids = [row[0] for row in cursor.fetchall()]
        cursor.execute("SELECT COUNT(*) FROM public.core_record_embeddings")
        total_existing_chunks = cursor.fetchone()[0]
        if not allow_rerun and (existing_spec_ids or total_existing_chunks):
            raise GateBlocked("first canonical pilot requires empty semantic tables after locks")
        if any(value != prepared.spec.embedding_spec_id for value in existing_spec_ids):
            raise GateBlocked("an unexpected embedding spec already exists")
        spec_exists = require_exact_spec(cursor, prepared.spec)
        cursor.execute(
            "SELECT COUNT(*) FROM public.core_record_embeddings WHERE embedding_spec_id = %s",
            (prepared.spec.embedding_spec_id,),
        )
        existing_chunk_count = cursor.fetchone()[0]
        if existing_chunk_count and not spec_exists:
            raise GateBlocked("chunks exist without their immutable embedding spec")
        expected_chunk_count = len(expected_chunk_rows(prepared))
        if spec_exists and existing_chunk_count != expected_chunk_count:
            raise GateBlocked("existing embedding spec does not have the complete bounded pilot")
        if spec_exists:
            validate_stored_pilot(cursor, prepared)
        if failure_at == "before_spec":
            raise InjectedFailure("injected before embedding spec")

        spec_inserted = int(repository.persist_spec(prepared.spec))
        if failure_at == "after_spec":
            raise InjectedFailure("injected after embedding spec")
        chunk_inserted = sum(
            repository.persist_chunks(
                core_record_id=item.selected.record_id,
                spec=prepared.spec,
                normalized_text=item.selected.normalized_text,
                chunks=item.chunks,
                vectors=item.vectors,
            )
            for item in prepared.embedded
        )
        if failure_at == "after_chunks":
            raise InjectedFailure("injected after pilot chunks")

        validate_stored_pilot(cursor, prepared)
        logical_rerun_inserted = sum(
            repository.persist_chunks(
                core_record_id=item.selected.record_id,
                spec=prepared.spec,
                normalized_text=item.selected.normalized_text,
                chunks=item.chunks,
                vectors=item.vectors,
            )
            for item in prepared.embedded
        )
        if logical_rerun_inserted != 0:
            raise GateBlocked("logical rerun would insert new pilot chunks")
        return {
            "spec_inserted": spec_inserted,
            "chunk_inserted": chunk_inserted,
            "logical_rerun_inserted": logical_rerun_inserted,
        }


def prepare_canonical_pilot(model_path: str | Path, *, allow_existing_pilot: bool = False) -> tuple[dict[str, Any], PreparedPilot]:
    preflight, selected = read_canonical_selection(allow_existing_pilot=allow_existing_pilot)
    # After source access, the model is constructed strictly from this local path.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    return preflight, prepare_pilot(LocalE5Encoder(model_path), selected)


def run_dry_run(model_path: str | Path) -> dict[str, Any]:
    preflight, prepared = prepare_canonical_pilot(model_path)
    embedded = prepared.embedded
    elapsed = sum(item.elapsed_seconds for item in embedded)
    chunks = sum(len(record.chunks) for record in embedded)
    return {
        "canonical_db_preflight": preflight,
        "pilot_selection_sha256": prepared.selection_sha256,
        "sample_selection_contract": {
            "max_records": MAX_RECORDS, "max_per_source": MAX_PER_SOURCE,
            "length_bands_per_source": 4, "max_per_length_band": MAX_PER_LENGTH_BAND,
            "ordering": "ntile by normalized_text UTF-8 octets plus id; round-robin band ordinal, source, band, id",
        },
        "sample_counts": selection_counts(item.selected for item in embedded),
        "chunk_distribution": chunk_distribution(embedded),
        "real_dry_run_performance": {
            "wall_seconds": elapsed,
            "records_per_second": len(embedded) / elapsed if elapsed else 0,
            "chunks_per_second": chunks / elapsed if elapsed else 0,
        },
        "in_memory_retrieval_smoke": retrieval_smoke(LocalE5Encoder(model_path), embedded),
        "slice_b_transaction_plan": slice_b_transaction_plan(),
    }


def run_write(model_path: str | Path, expected_spec_id: str | None, expected_selection_sha256: str | None) -> dict[str, Any]:
    preflight, prepared = prepare_canonical_pilot(model_path, allow_existing_pilot=True)
    if expected_spec_id != prepared.spec.embedding_spec_id:
        raise GateBlocked("--expected-spec-id does not confirm the frozen canonical spec")
    if expected_selection_sha256 != prepared.selection_sha256:
        raise GateBlocked("--expected-selection-sha256 does not confirm the recomputed pilot selection")
    connection = open_canonical_write()
    try:
        result = execute_pilot_write(connection, prepared, expected_selection_sha256)
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
    readback = open_canonical_readonly()
    try:
        with readback.cursor() as cursor:
            validate_stored_pilot(cursor, prepared)
    finally:
        readback.rollback()
        readback.close()
    return {
        "canonical_db_preflight": preflight,
        "pilot_selection_sha256": prepared.selection_sha256,
        "write_result": result,
        "post_commit_readback": "PASS",
    }


def require_write_intent(expected_spec_id: str | None, expected_selection_sha256: str | None) -> None:
    if expected_spec_id != EXPECTED_EMBEDDING_SPEC_ID:
        raise GateBlocked("--write requires the exact frozen --expected-spec-id")
    if (
        expected_selection_sha256 != EXPECTED_CANONICAL_PILOT_SELECTION_SHA256
    ):
        raise GateBlocked("--write requires the exact frozen --expected-selection-sha256")


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="default: canonical PostgreSQL read-only dry run")
    mode.add_argument("--write", action="store_true", help="requires both frozen identity confirmations")
    parser.add_argument("--model-path", required=True, help="already-validated local snapshot path")
    parser.add_argument("--expected-spec-id", help="required with --write; never contains a secret")
    parser.add_argument("--expected-selection-sha256", help="required with --write; content-free selection fingerprint")
    args = parser.parse_args()
    if args.write:
        require_write_intent(args.expected_spec_id, args.expected_selection_sha256)
        report = run_write(args.model_path, args.expected_spec_id, args.expected_selection_sha256)
    else:
        if args.expected_spec_id or args.expected_selection_sha256:
            raise GateBlocked("write confirmations require explicit --write")
        report = run_dry_run(args.model_path)
    print(json.dumps(report, ensure_ascii=True, sort_keys=True))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except GateBlocked as error:
        print(f"SEMANTIC_01C=BLOCKED: {error}", file=sys.stderr)
        raise SystemExit(2)
