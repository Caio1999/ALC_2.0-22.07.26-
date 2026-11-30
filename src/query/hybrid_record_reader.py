"""Read-only deterministic hybrid retrieval (PostgreSQL Full-Text + pgvector RRF)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from numbers import Real
from typing import Any

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader
from src.query.semantic_record_reader import (
    CANONICAL_EMBEDDING_SPEC_ID,
    SemanticRecordReader,
)
from src.semantic.embedding import LocalE5Encoder, vector_literal


@dataclass(frozen=True)
class HybridSearchHit:
    """Auditable deterministic Reciprocal Rank Fusion hit."""

    core_record_id: str
    rrf_score: float
    semantic_rank: int | None
    lexical_rank: int | None
    cosine_similarity: float | None
    lexical_rank_score: float | None
    best_chunk_index: int | None
    embedding_spec_id: str | None
    core_record: CoreRecord


class HybridRecordReader:
    """Combines exact pgvector similarity and PostgreSQL Full-Text Search via RRF."""

    _DEFAULT_LIMIT = 10
    _MAX_LIMIT = 100
    _DEFAULT_RRF_K = 60

    _SEMANTIC_SQL = """
        SELECT
            core_record_id::text AS core_record_id,
            embedding_spec_id,
            chunk_index,
            embedding <=> %s::vector AS cosine_distance
        FROM public.core_record_embeddings
        WHERE embedding_spec_id = %s
        ORDER BY cosine_distance ASC, core_record_id ASC, chunk_index ASC
        LIMIT %s
    """

    _LEXICAL_SQL = """
        WITH q AS (
            SELECT
                websearch_to_tsquery('portuguese', %s) AS tsq_pt,
                websearch_to_tsquery('simple', %s) AS tsq_simple
        ),
        doc_vectors AS (
            SELECT
                id::text AS core_record_id,
                setweight(to_tsvector('portuguese', coalesce(content->>'normalized_text', '')), 'A') ||
                setweight(to_tsvector('simple', coalesce(content->>'normalized_text', '')), 'B') AS tsv
            FROM public.core_records
            WHERE length(coalesce(content->>'normalized_text', '')) > 0
        )
        SELECT
            d.core_record_id,
            GREATEST(
                ts_rank_cd(d.tsv, q.tsq_pt),
                ts_rank_cd(d.tsv, q.tsq_simple)
            )::float8 AS lex_score
        FROM doc_vectors d
        CROSS JOIN q
        WHERE (q.tsq_pt <> ''::tsquery AND d.tsv @@ q.tsq_pt)
           OR (q.tsq_simple <> ''::tsquery AND d.tsv @@ q.tsq_simple)
        ORDER BY lex_score DESC, d.core_record_id ASC
        LIMIT %s
    """

    def __init__(
        self,
        postgres_connection: Any,
        encoder: LocalE5Encoder,
        *,
        rrf_k: int = _DEFAULT_RRF_K,
        semantic_weight: float = 1.0,
        lexical_weight: float = 1.0,
    ):
        if isinstance(rrf_k, bool) or not isinstance(rrf_k, int) or rrf_k < 1:
            raise ValueError("rrf_k must be a positive integer")
        if isinstance(semantic_weight, bool) or not isinstance(semantic_weight, Real) or semantic_weight < 0:
            raise ValueError("semantic_weight must be a non-negative number")
        if isinstance(lexical_weight, bool) or not isinstance(lexical_weight, Real) or lexical_weight < 0:
            raise ValueError("lexical_weight must be a non-negative number")
        if semantic_weight == 0 and lexical_weight == 0:
            raise ValueError("at least one retrieval weight must be positive")

        SemanticRecordReader._establish_read_only_session(postgres_connection)
        self.postgres_connection = postgres_connection
        self.encoder = encoder
        self.rrf_k = rrf_k
        self.semantic_weight = float(semantic_weight)
        self.lexical_weight = float(lexical_weight)
        self._core_record_reader = CoreRecordReader(postgres_connection)

    def search(
        self,
        query: str,
        limit: int = _DEFAULT_LIMIT,
        candidate_pool: int | None = None,
    ) -> list[HybridSearchHit]:
        query = SemanticRecordReader._validate_query(query)
        SemanticRecordReader._validate_limit(limit)
        if self.encoder.build_spec().embedding_spec_id != CANONICAL_EMBEDDING_SPEC_ID:
            raise ValueError("encoder embedding spec does not match the canonical semantic spec")

        pool = candidate_pool if candidate_pool is not None else max(limit * 5, 50)
        if isinstance(pool, bool) or not isinstance(pool, int) or pool < limit:
            raise ValueError("candidate_pool must be an integer >= limit")

        sem_by_record: dict[str, tuple[int, float, int, str]] = {}
        if self.semantic_weight > 0:
            query_vector = vector_literal(self.encoder.encode_query(query))
            cursor = self.postgres_connection.cursor()
            try:
                cursor.execute(
                    self._SEMANTIC_SQL,
                    (query_vector, CANONICAL_EMBEDDING_SPEC_ID, pool * 3),
                )
                sem_rows = cursor.fetchall()
            finally:
                cursor.close()

            for row in sem_rows:
                rec_id, spec_id, chunk_idx, dist = self._parse_semantic_row(row)
                if rec_id not in sem_by_record:
                    sem_by_record[rec_id] = (
                        len(sem_by_record) + 1,
                        1.0 - dist,
                        chunk_idx,
                        spec_id,
                    )
                    if len(sem_by_record) >= pool:
                        break

        lex_by_record: dict[str, tuple[int, float]] = {}
        if self.lexical_weight > 0:
            cursor = self.postgres_connection.cursor()
            try:
                cursor.execute(self._LEXICAL_SQL, (query, query, pool))
                lex_rows = cursor.fetchall()
            finally:
                cursor.close()

            for row in lex_rows:
                rec_id, lex_score = self._parse_lexical_row(row)
                if rec_id not in lex_by_record:
                    lex_by_record[rec_id] = (len(lex_by_record) + 1, lex_score)

        all_ids = sorted(set(sem_by_record) | set(lex_by_record))
        scored: list[tuple[float, int, str]] = []
        for rec_id in all_ids:
            score = 0.0
            if rec_id in sem_by_record:
                s_rank = sem_by_record[rec_id][0]
                score += self.semantic_weight / (self.rrf_k + s_rank)
            if rec_id in lex_by_record:
                l_rank = lex_by_record[rec_id][0]
                score += self.lexical_weight / (self.rrf_k + l_rank)
            best_chunk = sem_by_record[rec_id][2] if rec_id in sem_by_record else 1_000_000_000
            scored.append((score, best_chunk, rec_id))

        scored.sort(key=lambda item: (-round(item[0], 12), item[2], item[1]))
        top_items = scored[:limit]

        hits: list[HybridSearchHit] = []
        for rrf_score, _, rec_id in top_items:
            record = self._core_record_reader.get_by_id(rec_id)
            if record is None:
                raise ValueError(f"hybrid search references a missing CoreRecord: {rec_id}")
            if record.id != rec_id:
                raise ValueError("factual CoreRecord lookup returned a mismatched record id")

            sem_info = sem_by_record.get(rec_id)
            lex_info = lex_by_record.get(rec_id)
            hits.append(
                HybridSearchHit(
                    core_record_id=rec_id,
                    rrf_score=rrf_score,
                    semantic_rank=sem_info[0] if sem_info else None,
                    lexical_rank=lex_info[0] if lex_info else None,
                    cosine_similarity=sem_info[1] if sem_info else None,
                    lexical_rank_score=lex_info[1] if lex_info else None,
                    best_chunk_index=sem_info[2] if sem_info else None,
                    embedding_spec_id=sem_info[3] if sem_info else None,
                    core_record=record,
                )
            )
        return hits

    @staticmethod
    def _parse_semantic_row(row: Any) -> tuple[str, str, int, float]:
        if isinstance(row, Mapping):
            vals = (
                row.get("core_record_id"),
                row.get("embedding_spec_id"),
                row.get("chunk_index"),
                row.get("cosine_distance"),
            )
        else:
            vals = tuple(row)
        if len(vals) != 4:
            raise ValueError("semantic SQL returned an invalid row shape")
        rec_id, spec_id, chunk_idx, dist = vals
        if not isinstance(rec_id, str) or not rec_id:
            raise ValueError("invalid core_record_id in semantic row")
        if spec_id != CANONICAL_EMBEDDING_SPEC_ID:
            raise ValueError("non-canonical embedding spec in semantic row")
        if isinstance(chunk_idx, bool) or not isinstance(chunk_idx, int) or chunk_idx < 0:
            raise ValueError("invalid chunk_index in semantic row")
        if isinstance(dist, bool) or not isinstance(dist, Real):
            raise ValueError("invalid cosine_distance in semantic row")
        return rec_id, spec_id, chunk_idx, float(dist)

    @staticmethod
    def _parse_lexical_row(row: Any) -> tuple[str, float]:
        if isinstance(row, Mapping):
            vals = (row.get("core_record_id"), row.get("lex_score"))
        else:
            vals = tuple(row)
        if len(vals) != 2:
            raise ValueError("lexical SQL returned an invalid row shape")
        rec_id, score = vals
        if not isinstance(rec_id, str) or not rec_id:
            raise ValueError("invalid core_record_id in lexical row")
        if isinstance(score, bool) or not isinstance(score, Real):
            raise ValueError("invalid lex_score in lexical row")
        return rec_id, float(score)
