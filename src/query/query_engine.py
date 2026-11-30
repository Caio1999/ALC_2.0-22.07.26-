"""Read-only composable QueryEngine orchestrator (Phase 6A PostgreSQL factual + hybrid)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any

from src.core.schema_models import CoreRecord, Content
from src.query.core_record_reader import CoreRecordReader
from src.query.filters import filter_and_sanitize_records, is_alc_meta_noise, sanitize_export_artifacts
from src.query.graph_record_reader import GraphRecordReader
from src.query.hybrid_record_reader import HybridRecordReader, HybridSearchHit
from src.query.semantic_record_reader import SemanticRecordReader


@dataclass(frozen=True)
class QueryEngineResponse:
    """Three-layer read-only response backed strictly by factual CoreRecords."""

    status: str
    message: str | None
    factual: list[CoreRecord]
    structural: dict[str, Any]
    derived: dict[str, Any]
    hits: list[HybridSearchHit]


class QueryEngine:
    """Orchestrates factual, temporal, and hybrid retrieval without mutating state."""

    EMPTY_EVIDENCE_MESSAGE = "Ausência de evidência no Core para esta consulta"

    def __init__(
        self,
        postgres_connection: Any,
        encoder: Any,
        *,
        rrf_k: int = 60,
        semantic_weight: float = 1.0,
        lexical_weight: float = 1.2,
        neo4j_driver: Any | None = None,
    ):
        SemanticRecordReader._establish_read_only_session(postgres_connection)
        self.postgres_connection = postgres_connection
        self.core_reader = CoreRecordReader(postgres_connection)
        self.hybrid_reader = HybridRecordReader(
            postgres_connection,
            encoder,
            rrf_k=rrf_k,
            semantic_weight=semantic_weight,
            lexical_weight=lexical_weight,
        )
        self.graph_reader = (
            GraphRecordReader(neo4j_driver, postgres_connection)
            if neo4j_driver is not None
            else None
        )

    def by_time(
        self,
        start: datetime,
        end: datetime,
        *,
        source: str | None = None,
        limit: int = 50,
        exclude_meta_noise: bool = False,
        sanitize_text: bool = False,
    ) -> QueryEngineResponse:
        records = self.core_reader.get_by_time(start, end)
        if source is not None:
            records = [r for r in records if r.source == source]
        records, audit_metrics = filter_and_sanitize_records(
            records, exclude_meta_noise=exclude_meta_noise, sanitize_text=sanitize_text
        )
        records = records[:limit]
        return self._build_response(
            records=records,
            hits=[],
            mode="by_time",
            audit_metrics=audit_metrics,
            extra_structural={
                "window_start": start.isoformat(),
                "window_end": end.isoformat(),
                "source_filter": source,
            },
        )

    def semantic_search(
        self,
        query: str,
        *,
        limit: int = 10,
        start: datetime | None = None,
        end: datetime | None = None,
        source: str | None = None,
        candidate_pool: int | None = None,
        exclude_meta_noise: bool = False,
        sanitize_text: bool = False,
    ) -> QueryEngineResponse:
        raw_hits = self.hybrid_reader.search(query, limit=limit, candidate_pool=candidate_pool)
        filtered_hits: list[HybridSearchHit] = []
        for hit in raw_hits:
            rec = hit.core_record
            if source is not None and rec.source != source:
                continue
            if start is not None and rec.timestamp < start:
                continue
            if end is not None and rec.timestamp >= end:
                continue
            filtered_hits.append(hit)

        final_hits = []
        meta_noise_filtered_count = 0
        meta_noise_reasons: dict[str, int] = {}
        sanitized_count = 0

        for hit in filtered_hits:
            rec = hit.core_record
            if exclude_meta_noise and is_alc_meta_noise(rec):
                meta_noise_filtered_count += 1
                reason = "alc_meta_development_noise"
                meta_noise_reasons[reason] = meta_noise_reasons.get(reason, 0) + 1
                continue

            target_rec = rec
            if sanitize_text and rec.content:
                new_norm = sanitize_export_artifacts(rec.content.normalized_text)
                new_raw = sanitize_export_artifacts(rec.content.raw_text)
                if new_norm != rec.content.normalized_text or new_raw != rec.content.raw_text:
                    sanitized_count += 1
                    new_content = Content(raw_text=new_raw, normalized_text=new_norm)
                    target_rec = rec.model_copy(update={"content": new_content})

            if target_rec is not rec:
                hit = HybridSearchHit(
                    core_record_id=hit.core_record_id,
                    core_record=target_rec,
                    semantic_score=hit.semantic_score,
                    lexical_score=hit.lexical_score,
                    rrf_score=hit.rrf_score,
                    semantic_rank=hit.semantic_rank,
                    lexical_rank=hit.lexical_rank,
                )
            final_hits.append(hit)

        final_hits = final_hits[:limit]
        records = [h.core_record for h in final_hits]
        audit_metrics = {
            "meta_noise_filtered_count": meta_noise_filtered_count,
            "meta_noise_reasons": meta_noise_reasons,
            "sanitized_record_count": sanitized_count,
        }
        return self._build_response(
            records=records,
            hits=final_hits,
            mode="semantic_search",
            audit_metrics=audit_metrics,
            extra_structural={
                "query": query,
                "source_filter": source,
                "window_start": start.isoformat() if start is not None else None,
                "window_end": end.isoformat() if end is not None else None,
            },
        )

    def by_entity(
        self,
        entity_name: str,
        *,
        source: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int = 10,
        exclude_meta_noise: bool = False,
        sanitize_text: bool = False,
    ) -> QueryEngineResponse:
        reader = self._require_graph_reader()
        result = reader.search_by_entity(
            entity_name, source=source, start=start, end=end, limit=limit
        )
        records, audit_metrics = filter_and_sanitize_records(
            result.records, exclude_meta_noise=exclude_meta_noise, sanitize_text=sanitize_text
        )
        records = records[:limit]
        return self._build_response(
            records=records,
            hits=[],
            mode="by_entity",
            audit_metrics=audit_metrics,
            extra_structural={
                "entity_name": entity_name,
                "source_filter": source,
                "window_start": start.isoformat() if start is not None else None,
                "window_end": end.isoformat() if end is not None else None,
                "graph_match_count": result.graph_match_count,
                "orphan_records_filtered": result.orphan_records_filtered,
                "reconciled_record_count": len(records),
            },
        )

    def by_relation(
        self,
        relation_query: str,
        *,
        source: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int = 10,
        exclude_meta_noise: bool = False,
        sanitize_text: bool = False,
    ) -> QueryEngineResponse:
        reader = self._require_graph_reader()
        result = reader.search_by_relation(
            relation_query, source=source, start=start, end=end, limit=limit
        )
        records, audit_metrics = filter_and_sanitize_records(
            result.records, exclude_meta_noise=exclude_meta_noise, sanitize_text=sanitize_text
        )
        records = records[:limit]
        return self._build_response(
            records=records,
            hits=[],
            mode="by_relation",
            audit_metrics=audit_metrics,
            extra_structural={
                "relation_type": relation_query.strip().upper() if isinstance(relation_query, str) else relation_query,
                "source_filter": source,
                "window_start": start.isoformat() if start is not None else None,
                "window_end": end.isoformat() if end is not None else None,
                "graph_match_count": result.graph_match_count,
                "orphan_records_filtered": result.orphan_records_filtered,
                "reconciled_record_count": len(records),
            },
        )

    def _require_graph_reader(self) -> GraphRecordReader:
        if self.graph_reader is None:
            raise RuntimeError("Neo4j driver is required for by_entity and by_relation")
        return self.graph_reader

    def _build_response(
        self,
        *,
        records: list[CoreRecord],
        hits: list[HybridSearchHit],
        mode: str,
        extra_structural: dict[str, Any],
        audit_metrics: dict[str, Any] | None = None,
    ) -> QueryEngineResponse:
        audit = audit_metrics or {
            "meta_noise_filtered_count": 0,
            "meta_noise_reasons": {},
            "sanitized_record_count": 0,
        }
        if not records:
            return QueryEngineResponse(
                status="empty",
                message=self.EMPTY_EVIDENCE_MESSAGE,
                factual=[],
                structural={
                    "mode": mode,
                    "record_count": 0,
                    "record_ids": [],
                    "sources": {},
                    **extra_structural,
                },
                derived={
                    "evidence_backed": False,
                    "synthesis": None,
                    **audit,
                },
                hits=[],
            )

        sources_count: dict[str, int] = {}
        for rec in records:
            sources_count[rec.source] = sources_count.get(rec.source, 0) + 1

        ranked_evidence = [
            {
                "core_record_id": h.core_record_id,
                "rrf_score": h.rrf_score,
                "semantic_rank": h.semantic_rank,
                "lexical_rank": h.lexical_rank,
            }
            for h in hits
        ]

        return QueryEngineResponse(
            status="ok",
            message=None,
            factual=records,
            structural={
                "mode": mode,
                "record_count": len(records),
                "record_ids": [r.id for r in records],
                "sources": sources_count,
                **extra_structural,
            },
            derived={
                "evidence_backed": True,
                "record_count": len(records),
                "ranked_evidence": ranked_evidence,
                **audit,
            },
            hits=hits,
        )
