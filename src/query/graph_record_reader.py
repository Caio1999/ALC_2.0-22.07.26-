"""Read-only Neo4j graph traversal reconciled against PostgreSQL CoreRecords."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any

try:  # Keep import failure explicit when graph traversal is requested.
    from neo4j import READ_ACCESS
except ImportError:  # pragma: no cover - exercised only in incomplete runtimes
    READ_ACCESS = None

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader


@dataclass(frozen=True)
class GraphRecordSearchResult:
    """Auditable graph candidates after reconciliation with the factual Core."""

    records: list[CoreRecord]
    graph_record_ids: list[str]
    orphan_records_filtered: int

    @property
    def graph_match_count(self) -> int:
        return len(self.graph_record_ids)


class GraphRecordReader:
    """Traverse Neo4j through an enforced read transaction and reconcile every ID."""

    _DEFAULT_LIMIT = 10
    _MAX_LIMIT = 100

    _ENTITY_QUERY = """
        MATCH (entity:Entity)-[:MENTIONED_IN]->(record:CoreRecord)
        WHERE toLower(entity.name) = toLower($entity_name)
          AND ($source IS NULL OR record.source = $source)
          AND ($start IS NULL OR record.timestamp >= $start)
          AND ($end IS NULL OR record.timestamp < $end)
        RETURN DISTINCT record.id AS core_record_id
        ORDER BY core_record_id ASC
        LIMIT $limit
    """

    _RELATION_QUERY = """
        MATCH (left)-[relation]->(right)
        WHERE type(relation) = $relation_type
        WITH relation, left, right,
             [node IN [left, right] WHERE node:CoreRecord | node.id] AS direct_record_ids
        OPTIONAL MATCH (left:Entity)-[:MENTIONED_IN]->(left_record:CoreRecord)
        OPTIONAL MATCH (right:Entity)-[:MENTIONED_IN]->(right_record:CoreRecord)
        WITH direct_record_ids + [left_record.id, right_record.id, relation.provenance]
             AS candidate_ids
        UNWIND candidate_ids AS core_record_id
        MATCH (record:CoreRecord {id: core_record_id})
        WHERE core_record_id IS NOT NULL
          AND ($source IS NULL OR record.source = $source)
          AND ($start IS NULL OR record.timestamp >= $start)
          AND ($end IS NULL OR record.timestamp < $end)
        RETURN DISTINCT record.id AS core_record_id
        ORDER BY core_record_id ASC
        LIMIT $limit
    """

    def __init__(self, neo4j_driver: Any, postgres_connection: Any):
        if READ_ACCESS is None:
            raise RuntimeError("neo4j driver package is required for read-only graph queries")
        if neo4j_driver is None or not callable(getattr(neo4j_driver, "session", None)):
            raise ValueError("neo4j_driver must provide session(default_access_mode=READ_ACCESS)")
        self.neo4j_driver = neo4j_driver
        self.core_reader = CoreRecordReader(postgres_connection)

    def search_by_entity(
        self,
        entity_name: str,
        *,
        source: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int = _DEFAULT_LIMIT,
    ) -> GraphRecordSearchResult:
        entity_name = self._validate_text(entity_name, "entity_name")
        return self._search(
            self._ENTITY_QUERY,
            {
                "entity_name": entity_name,
                **self._filter_params(source=source, start=start, end=end, limit=limit),
            },
        )

    def search_by_relation(
        self,
        relation_type: str,
        *,
        source: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int = _DEFAULT_LIMIT,
    ) -> GraphRecordSearchResult:
        relation_type = self._validate_text(relation_type, "relation_type").upper()
        return self._search(
            self._RELATION_QUERY,
            {
                "relation_type": relation_type,
                **self._filter_params(source=source, start=start, end=end, limit=limit),
            },
        )

    def _search(self, query: str, parameters: dict[str, Any]) -> GraphRecordSearchResult:
        ids = self._execute_read(query, parameters)
        records: list[CoreRecord] = []
        orphan_records_filtered = 0
        for record_id in ids:
            record = self.core_reader.get_by_id(record_id)
            if record is None:
                orphan_records_filtered += 1
                continue
            if record.id != record_id:
                raise ValueError("PostgreSQL factual lookup returned a mismatched CoreRecord id")
            records.append(record)
        return GraphRecordSearchResult(
            records=records,
            graph_record_ids=ids,
            orphan_records_filtered=orphan_records_filtered,
        )

    def _execute_read(self, query: str, parameters: dict[str, Any]) -> list[str]:
        try:
            session = self.neo4j_driver.session(default_access_mode=READ_ACCESS)
        except Exception as error:
            raise RuntimeError("failed to establish a Neo4j read-only session") from error

        try:
            execute_read = getattr(session, "execute_read", None)
            if not callable(execute_read):
                raise RuntimeError("Neo4j session must support execute_read for graph queries")

            def run_query(transaction: Any) -> list[str]:
                result = transaction.run(query, **parameters)
                return self._parse_record_ids(result)

            return execute_read(run_query)
        except RuntimeError:
            raise
        except Exception as error:
            raise RuntimeError("Neo4j read-only graph query failed") from error
        finally:
            close = getattr(session, "close", None)
            if callable(close):
                close()

    @staticmethod
    def _parse_record_ids(rows: Any) -> list[str]:
        ids: list[str] = []
        for row in rows:
            value = row.get("core_record_id") if isinstance(row, Mapping) else row["core_record_id"]
            if not isinstance(value, str) or not value:
                raise ValueError("Neo4j graph query returned an invalid core_record_id")
            if value not in ids:
                ids.append(value)
        return ids

    @classmethod
    def _filter_params(
        cls,
        *,
        source: str | None,
        start: datetime | None,
        end: datetime | None,
        limit: int,
    ) -> dict[str, Any]:
        if source is not None:
            source = cls._validate_text(source, "source")
        cls._validate_window(start, end)
        cls._validate_limit(limit)
        return {
            "source": source,
            "start": start.isoformat() if start is not None else None,
            "end": end.isoformat() if end is not None else None,
            "limit": limit,
        }

    @staticmethod
    def _validate_text(value: str, name: str) -> str:
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")
        value = value.strip()
        if not value:
            raise ValueError(f"{name} must not be empty")
        return value

    @classmethod
    def _validate_limit(cls, limit: int) -> None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an integer")
        if not 1 <= limit <= cls._MAX_LIMIT:
            raise ValueError(f"limit must be between 1 and {cls._MAX_LIMIT}")

    @staticmethod
    def _validate_window(start: datetime | None, end: datetime | None) -> None:
        for value, name in ((start, "start"), (end, "end")):
            if value is not None and (not isinstance(value, datetime) or value.tzinfo is None):
                raise ValueError(f"{name} must be a timezone-aware datetime")
        if start is not None and end is not None and start >= end:
            raise ValueError("start must be before end")
