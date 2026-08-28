from collections.abc import Mapping
from datetime import datetime
from typing import Any, Optional

from src.core.schema_models import CoreRecord


class CoreRecordReader:
    """Recupera CoreRecords factuais do PostgreSQL sem alterar o Core."""

    _COLUMNS = (
        "id",
        "schema_version",
        "previous_version_id",
        "system_status",
        "type",
        "source",
        "source_id",
        "source_item_id",
        "source_occurrence_key",
        "source_state_sha256",
        "record_state_sha256",
        "version_reason",
        "timestamp",
        "content",
        "entities",
        "events",
        "relations",
        "provenance",
        "confidence",
        "version",
    )

    _SELECT = """
        SELECT
            id, schema_version, previous_version_id, system_status,
            type, source, source_id, source_item_id, source_occurrence_key,
            source_state_sha256, record_state_sha256, version_reason,
            timestamp, content, entities, events, relations, provenance,
            confidence, version
        FROM core_records
    """
    _SELECT_BY_ID = _SELECT + " WHERE id = %s"
    _SELECT_BY_SOURCE_ID = _SELECT + " WHERE source_id = %s"
    _SELECT_BY_TIME = (
        _SELECT
        + " WHERE timestamp >= %s AND timestamp < %s"
        + " ORDER BY timestamp ASC, id ASC"
    )
    _SELECT_BY_TEXT = (
        _SELECT
        + " WHERE content ->> 'normalized_text' ILIKE %s ESCAPE E'\\\\'"
        + " ORDER BY timestamp ASC, id ASC LIMIT %s"
    )
    _MAX_TEXT_LIMIT = 100

    def __init__(self, postgres_connection: Any):
        self.postgres_connection = postgres_connection

    def get_by_id(self, record_id: str) -> Optional[CoreRecord]:
        return self._get_one(self._SELECT_BY_ID, record_id)

    def get_by_source_id(self, source_id: str) -> Optional[CoreRecord]:
        return self._get_one(self._SELECT_BY_SOURCE_ID, source_id)

    def get_by_time(self, start: datetime, end: datetime) -> list[CoreRecord]:
        """Consulta timestamps persistidos com limites timezone-aware em [start, end)."""
        self._validate_time_bounds(start, end)

        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._SELECT_BY_TIME, (start, end))
            rows = cursor.fetchall()
        finally:
            cursor.close()

        return [CoreRecord.model_validate(self._row_to_data(row)) for row in rows]

    def get_by_text(self, query: str, limit: int = 100) -> list[CoreRecord]:
        """Busca literalmente em normalized_text, sem alterar o Core."""
        if not isinstance(query, str):
            raise TypeError("query must be a string")
        query = query.strip()
        if not query:
            raise ValueError("query must not be empty")
        self._validate_text_limit(limit)

        escaped_query = query.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        pattern = f"%{escaped_query}%"

        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._SELECT_BY_TEXT, (pattern, limit))
            rows = cursor.fetchall()
            return [CoreRecord.model_validate(self._row_to_data(row)) for row in rows]
        finally:
            cursor.close()

    @classmethod
    def _validate_text_limit(cls, limit: int) -> None:
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError("limit must be an integer")
        if not 1 <= limit <= cls._MAX_TEXT_LIMIT:
            raise ValueError(f"limit must be between 1 and {cls._MAX_TEXT_LIMIT}")

    @staticmethod
    def _validate_time_bounds(start: datetime, end: datetime) -> None:
        if not isinstance(start, datetime) or not isinstance(end, datetime):
            raise TypeError("start and end must be datetime instances")
        if start.tzinfo is None or start.utcoffset() is None:
            raise ValueError("start must be timezone-aware")
        if end.tzinfo is None or end.utcoffset() is None:
            raise ValueError("end must be timezone-aware")
        if start >= end:
            raise ValueError("start must be earlier than end")

    def _get_one(self, query: str, value: str) -> Optional[CoreRecord]:
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(query, (value,))
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            return None

        return CoreRecord.model_validate(self._row_to_data(row))

    @classmethod
    def _row_to_data(cls, row: Any) -> dict[str, Any]:
        if isinstance(row, Mapping):
            return dict(row)
        return dict(zip(cls._COLUMNS, row, strict=True))
