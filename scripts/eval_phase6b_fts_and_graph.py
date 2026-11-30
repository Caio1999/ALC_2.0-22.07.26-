"""Read-only Phase 6B operational proof; output is aggregate metrics only."""

from __future__ import annotations

import math
import os
import sys
import time
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import psycopg2
from neo4j import GraphDatabase, READ_ACCESS

from src.query.graph_record_reader import GraphRecordReader
from src.query.hybrid_record_reader import HybridRecordReader
from src.query.query_engine import QueryEngine
from src.query.semantic_record_reader import CANONICAL_EMBEDDING_SPEC_ID
from src.semantic.embedding import LocalE5Encoder


_SYNTHETIC_QUERIES = tuple(f"tema sintetico {index:02d}" for index in range(1, 51))


def _load_local_env() -> None:
    for line in Path(".env").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def _percentile(values: list[float], percentile: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * percentile / 100
    lower, upper = math.floor(position), math.ceil(position)
    return ordered[lower] if lower == upper else ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


class _SpecOnlyEncoder:
    def build_spec(self):
        return type("Spec", (), {"embedding_spec_id": CANONICAL_EMBEDDING_SPEC_ID})()


class _CanonicalEncoder:
    def __init__(self, encoder: LocalE5Encoder):
        self._encoder = encoder

    def build_spec(self):
        return _SpecOnlyEncoder().build_spec()

    def encode_query(self, query: str):
        return self._encoder.encode_query(query)


def _postgres_connection():
    return psycopg2.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        port=int(os.environ.get("POSTGRES_PORT", "5432")),
        dbname=os.environ.get("POSTGRES_DB", "alc_core"),
        user=os.environ.get("POSTGRES_USER", "alc_admin"),
        password=os.environ["POSTGRES_PASSWORD"],
    )


def _postgres_count(connection) -> int:
    cursor = connection.cursor()
    try:
        cursor.execute("SELECT COUNT(*) FROM public.core_records")
        return int(cursor.fetchone()[0])
    finally:
        cursor.close()
        connection.rollback()


def _neo4j_count(driver) -> int:
    with driver.session(default_access_mode=READ_ACCESS) as session:
        return session.execute_read(
            lambda transaction: int(transaction.run("MATCH (record:CoreRecord) RETURN count(record) AS count").single()["count"])
        )


def _sample_graph_terms(driver) -> tuple[str, str]:
    with driver.session(default_access_mode=READ_ACCESS) as session:
        def read_terms(transaction):
            entity = transaction.run(
                "MATCH (entity:Entity)-[:MENTIONED_IN]->(:CoreRecord) RETURN entity.name AS name ORDER BY entity.id ASC LIMIT 1"
            ).single()
            relation = transaction.run(
                "MATCH (:Entity)-[relation]->(:Entity) RETURN type(relation) AS type ORDER BY type ASC LIMIT 1"
            ).single()
            if entity is None or relation is None:
                raise RuntimeError("graph smoke prerequisites are unavailable")
            return entity["name"], relation["type"]

        return session.execute_read(read_terms)


def main() -> int:
    _load_local_env()
    postgres = _postgres_connection()
    driver = GraphDatabase.driver(
        os.environ.get("NEO4J_URI", "bolt://localhost:7687"),
        auth=(os.environ.get("NEO4J_USER", "neo4j"), os.environ["NEO4J_PASSWORD"]),
    )
    try:
        postgres.set_session(readonly=True)
        pg_before = _postgres_count(postgres)
        neo_before = _neo4j_count(driver)

        lexical_reader = HybridRecordReader(postgres, _SpecOnlyEncoder(), semantic_weight=0, lexical_weight=1)
        lexical_ms: list[float] = []
        for query in _SYNTHETIC_QUERIES:
            started = time.perf_counter()
            lexical_reader.search(query, limit=5, candidate_pool=25)
            lexical_ms.append((time.perf_counter() - started) * 1000)

        postgres.rollback()
        hybrid_ms: list[float] = []
        hybrid_reader = HybridRecordReader(
            postgres,
            _CanonicalEncoder(LocalE5Encoder(os.environ.get("ALC_SEMANTIC_MODEL_PATH", ""))),
            semantic_weight=1.0,
            lexical_weight=1.2,
        )
        for query in _SYNTHETIC_QUERIES:
            started = time.perf_counter()
            hybrid_reader.search(query, limit=5, candidate_pool=25)
            hybrid_ms.append((time.perf_counter() - started) * 1000)

        postgres.rollback()
        entity_name, relation_type = _sample_graph_terms(driver)
        engine = QueryEngine(postgres, _SpecOnlyEncoder(), neo4j_driver=driver)
        entity_response = engine.by_entity(entity_name, limit=10)
        relation_response = engine.by_relation(relation_type, limit=10)

        pg_after = _postgres_count(postgres)
        neo_after = _neo4j_count(driver)
        metrics = {
            "queries": len(_SYNTHETIC_QUERIES),
            "lexical_p50_ms": _percentile(lexical_ms, 50),
            "lexical_p95_ms": _percentile(lexical_ms, 95),
            "hybrid_p50_ms": _percentile(hybrid_ms, 50),
            "hybrid_p95_ms": _percentile(hybrid_ms, 95),
            "postgres_core_records_before": pg_before,
            "postgres_core_records_after": pg_after,
            "neo4j_core_records_before": neo_before,
            "neo4j_core_records_after": neo_after,
            "entity_graph_matches": entity_response.structural["graph_match_count"],
            "entity_reconciled": entity_response.structural["reconciled_record_count"],
            "entity_orphans_filtered": entity_response.structural["orphan_records_filtered"],
            "relation_graph_matches": relation_response.structural["graph_match_count"],
            "relation_reconciled": relation_response.structural["reconciled_record_count"],
            "relation_orphans_filtered": relation_response.structural["orphan_records_filtered"],
            "postgres_mutations": int(pg_before != pg_after),
            "neo4j_mutations": int(neo_before != neo_after),
        }
        for key, value in metrics.items():
            print(f"{key}={value:.2f}" if isinstance(value, float) else f"{key}={value}")
        passed = (
            metrics["lexical_p95_ms"] < 100
            and pg_before == 7984
            and neo_before == 7986
            and pg_before == pg_after
            and neo_before == neo_after
        )
        print(f"eval_status={int(passed)}")
        return 0 if passed else 1
    finally:
        postgres.close()
        driver.close()


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        print("eval_status=0")
        raise SystemExit(1)
