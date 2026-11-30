"""Read-only semantic retrieval over the explicitly selected V3 embedding spec."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Real
from typing import Any

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader
from src.semantic.embedding import LocalE5Encoder, vector_literal


CANONICAL_EMBEDDING_SPEC_ID = (
    "bbb4dcab20c43c6e4d87b2a50b4224831da314f336b3ae28bfbae1311d1c33b2"
)
LINUX_RUNTIME_EMBEDDING_SPEC_ID = (
    "6b270b5fe050c39a2530984e1c47e0f603446ceff7b50489c2ffbea3bd818ce9"
)
COMPATIBLE_EMBEDDING_SPEC_IDS = (
    CANONICAL_EMBEDDING_SPEC_ID,
    LINUX_RUNTIME_EMBEDDING_SPEC_ID,
)


@dataclass(frozen=True)
class SemanticSearchHit:
    """An auditable exact cosine match and its factual CoreRecord."""

    core_record_id: str
    embedding_spec_id: str
    chunk_index: int
    token_start: int
    token_end: int
    cosine_distance: float
    cosine_similarity: float
    core_record: CoreRecord


class SemanticRecordReader:
    """Read an explicitly selected semantic projection without mutating it."""

    _DEFAULT_LIMIT = 10
    _MAX_LIMIT = 100
    _SEARCH_SQL = """
        WITH ranked_embeddings AS MATERIALIZED (
            SELECT
                core_record_id::text AS core_record_id,
                embedding_spec_id,
                chunk_index,
                token_start,
                token_end,
                embedding <=> %s::vector AS cosine_distance
            FROM public.core_record_embeddings
            WHERE embedding_spec_id = ANY(%s)
        )
        SELECT
            core_record_id,
            embedding_spec_id,
            chunk_index,
            token_start,
            token_end,
            cosine_distance
        FROM ranked_embeddings
        ORDER BY cosine_distance ASC, core_record_id ASC, chunk_index ASC
        LIMIT %s
    """

    def __init__(self, postgres_connection: Any, encoder: LocalE5Encoder):
        self._establish_read_only_session(postgres_connection)
        self.postgres_connection = postgres_connection
        self.encoder = encoder
        self._core_record_reader = CoreRecordReader(postgres_connection)

    def search(self, query: str, limit: int = _DEFAULT_LIMIT) -> list[SemanticSearchHit]:
        query = self._validate_query(query)
        self._validate_limit(limit)
        self._validate_canonical_spec()

        query_vector = vector_literal(self.encoder.encode_query(query))
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(
                self._SEARCH_SQL,
                (query_vector, list(COMPATIBLE_EMBEDDING_SPEC_IDS), limit),
            )
            rows = cursor.fetchall()
        finally:
            cursor.close()

        records_by_id: dict[str, CoreRecord] = {}
        hits: list[SemanticSearchHit] = []
        for row in rows:
            (
                core_record_id,
                embedding_spec_id,
                chunk_index,
                token_start,
                token_end,
                cosine_distance,
            ) = self._embedding_row(row)
            if core_record_id not in records_by_id:
                record = self._core_record_reader.get_by_id(core_record_id)
                if record is None:
                    raise ValueError(
                        "semantic embedding references a missing CoreRecord: "
                        f"{core_record_id}"
                    )
                if record.id != core_record_id:
                    raise ValueError("factual CoreRecord lookup returned a mismatched record id")
                records_by_id[core_record_id] = record
            hits.append(
                SemanticSearchHit(
                    core_record_id=core_record_id,
                    embedding_spec_id=embedding_spec_id,
                    chunk_index=chunk_index,
                    token_start=token_start,
                    token_end=token_end,
                    cosine_distance=cosine_distance,
                    cosine_similarity=1.0 - cosine_distance,
                    core_record=records_by_id[core_record_id],
                )
            )
        return hits

    @staticmethod
    def _validate_query(query: str) -> str:
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        query = query.strip()
        if not query:
            raise ValueError("query must not be empty")
        return query

    @classmethod
    def _validate_limit(cls, limit: int) -> None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an integer")
        if not 1 <= limit <= cls._MAX_LIMIT:
            raise ValueError(f"limit must be between 1 and {cls._MAX_LIMIT}")

    def _validate_canonical_spec(self) -> None:
        if self.encoder.build_spec().embedding_spec_id not in COMPATIBLE_EMBEDDING_SPEC_IDS:
            raise ValueError("encoder embedding spec does not match the canonical semantic spec")

    @staticmethod
    def _establish_read_only_session(postgres_connection: Any) -> None:
        try:
            postgres_connection.set_session(readonly=True)
        except AttributeError as error:
            raise RuntimeError(
                "PostgreSQL connection must support set_session(readonly=True)"
            ) from error
        except Exception as error:
            raise RuntimeError("failed to establish a read-only PostgreSQL session") from error

    @staticmethod
    def _embedding_row(row: Any) -> tuple[str, str, int, int, int, float]:
        if isinstance(row, Mapping):
            values = (
                row.get("core_record_id"),
                row.get("embedding_spec_id"),
                row.get("chunk_index"),
                row.get("token_start"),
                row.get("token_end"),
                row.get("cosine_distance"),
            )
        else:
            values = tuple(row)
        if len(values) != 6:
            raise ValueError("semantic search returned an invalid row shape")
        core_record_id, embedding_spec_id, chunk_index, token_start, token_end, distance = values
        if not isinstance(core_record_id, str) or not core_record_id:
            raise ValueError("semantic search returned an invalid core_record_id")
        if embedding_spec_id not in COMPATIBLE_EMBEDDING_SPEC_IDS:
            raise ValueError("semantic search returned a non-canonical embedding spec")
        for name, value in (
            ("chunk_index", chunk_index),
            ("token_start", token_start),
            ("token_end", token_end),
        ):
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"semantic search returned an invalid {name}")
        if chunk_index < 0 or token_start < 0 or token_end <= token_start:
            raise ValueError("semantic search returned invalid chunk offsets")
        if isinstance(distance, bool) or not isinstance(distance, Real):
            raise ValueError("semantic search returned an invalid cosine distance")
        return (
            core_record_id,
            embedding_spec_id,
            chunk_index,
            token_start,
            token_end,
            float(distance),
        )
