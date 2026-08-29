from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

from src.core.schema_models import CoreRecord


@dataclass(frozen=True)
class RecordCursor:
    timestamp: datetime
    id: str


@dataclass(frozen=True)
class RecordPage:
    records: list[CoreRecord]
    next_cursor: RecordCursor | None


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
    _DEFAULT_PAGE_SIZE = 50
    _MAX_PAGE_SIZE = 100
    _COUNT_RECORDS = "SELECT COUNT(*) FROM core_records"
    _COUNT_BY_SOURCE = (
        "SELECT source, COUNT(*) FROM core_records GROUP BY source ORDER BY source ASC"
    )
    _TIME_BOUNDS = "SELECT MIN(timestamp), MAX(timestamp) FROM core_records"
    _SELECT_CHILDREN = _SELECT + " WHERE previous_version_id = %s"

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

    def count_records(self) -> int:
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._COUNT_RECORDS, ())
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            raise ValueError("count query returned no row")
        value = row[0] if not isinstance(row, Mapping) else next(iter(row.values()))
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("count query returned an invalid value")
        return value

    def count_by_source(self) -> list[tuple[str, int]]:
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._COUNT_BY_SOURCE, ())
            rows = cursor.fetchall()
        finally:
            cursor.close()

        result: list[tuple[str, int]] = []
        for row in rows:
            source, count = tuple(row.values()) if isinstance(row, Mapping) else row
            if not isinstance(source, str) or isinstance(count, bool) or not isinstance(count, int):
                raise ValueError("source count query returned an invalid row")
            result.append((source, count))
        return result

    def get_time_bounds(self) -> tuple[datetime | None, datetime | None]:
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._TIME_BOUNDS, ())
            row = cursor.fetchone()
        finally:
            cursor.close()

        if row is None:
            raise ValueError("time bounds query returned no row")
        start, end = tuple(row.values()) if isinstance(row, Mapping) else row
        if start is None and end is None:
            return None, None
        self._validate_aware_datetime(start, "minimum timestamp")
        self._validate_aware_datetime(end, "maximum timestamp")
        return start, end

    def list_records(
        self,
        *,
        source: str | None = None,
        start: datetime | None = None,
        end: datetime | None = None,
        text: str | None = None,
        page_size: int = _DEFAULT_PAGE_SIZE,
        cursor: RecordCursor | None = None,
    ) -> RecordPage:
        source = self._validate_optional_text(source, "source")
        text = self._validate_optional_text(text, "text")
        self._validate_optional_time_bounds(start, end)
        self._validate_page_size(page_size)
        self._validate_cursor(cursor)

        conditions: list[str] = []
        params: list[Any] = []
        if source is not None:
            conditions.append("source = %s")
            params.append(source)
        if start is not None:
            conditions.append("timestamp >= %s")
            params.append(start)
        if end is not None:
            conditions.append("timestamp < %s")
            params.append(end)
        if text is not None:
            conditions.append("content ->> 'normalized_text' ILIKE %s ESCAPE E'\\\\'")
            params.append(f"%{self._escape_like(text)}%")
        if cursor is not None:
            conditions.append("(timestamp, id) < (%s, %s)")
            params.extend((cursor.timestamp, cursor.id))

        query = self._SELECT
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY timestamp DESC, id DESC LIMIT %s"
        params.append(page_size + 1)

        db_cursor = self.postgres_connection.cursor()
        try:
            db_cursor.execute(query, tuple(params))
            rows = db_cursor.fetchall()
            records = [CoreRecord.model_validate(self._row_to_data(row)) for row in rows]
        finally:
            db_cursor.close()

        has_next_page = len(records) > page_size
        page_records = records[:page_size]
        next_cursor = (
            RecordCursor(timestamp=page_records[-1].timestamp, id=page_records[-1].id)
            if has_next_page and page_records
            else None
        )
        return RecordPage(records=page_records, next_cursor=next_cursor)

    def get_lineage(self, record_id: str) -> list[CoreRecord]:
        """Recupera somente a cadeia persistida de predecessores/sucessores."""
        current = self.get_by_id(record_id)
        if current is None:
            return []

        seen_ids: set[str] = set()
        ancestors: list[CoreRecord] = []
        node = current
        while node.previous_version_id is not None:
            self._raise_if_lineage_cycle(seen_ids, node.id)
            ancestor = self.get_by_id(node.previous_version_id)
            if ancestor is None:
                raise ValueError("persisted lineage references a missing predecessor")
            ancestors.append(ancestor)
            node = ancestor
        self._raise_if_lineage_cycle(seen_ids, node.id)
        chain = list(reversed(ancestors)) + [current]

        node = current
        while True:
            children = self._get_children(node.id)
            if not children:
                return chain
            if len(children) != 1:
                raise ValueError("persisted lineage contains multiple successors")
            child = children[0]
            self._raise_if_lineage_cycle(seen_ids, child.id)
            chain.append(child)
            node = child

    def _get_children(self, previous_version_id: str) -> list[CoreRecord]:
        cursor = self.postgres_connection.cursor()
        try:
            cursor.execute(self._SELECT_CHILDREN, (previous_version_id,))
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

    @classmethod
    def _validate_page_size(cls, page_size: int) -> None:
        if isinstance(page_size, bool) or not isinstance(page_size, int):
            raise TypeError("page_size must be an integer")
        if not 1 <= page_size <= cls._MAX_PAGE_SIZE:
            raise ValueError(f"page_size must be between 1 and {cls._MAX_PAGE_SIZE}")

    @staticmethod
    def _validate_optional_text(value: str | None, name: str) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str):
            raise TypeError(f"{name} must be a string")
        value = value.strip()
        if not value:
            raise ValueError(f"{name} must not be empty")
        return value

    @classmethod
    def _validate_optional_time_bounds(
        cls, start: datetime | None, end: datetime | None
    ) -> None:
        if start is not None:
            cls._validate_aware_datetime(start, "start")
        if end is not None:
            cls._validate_aware_datetime(end, "end")
        if start is not None and end is not None and start >= end:
            raise ValueError("start must be earlier than end")

    @staticmethod
    def _validate_aware_datetime(value: Any, name: str) -> None:
        if not isinstance(value, datetime):
            raise TypeError(f"{name} must be a datetime instance")
        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError(f"{name} must be timezone-aware")

    @classmethod
    def _validate_cursor(cls, cursor: RecordCursor | None) -> None:
        if cursor is None:
            return
        if not isinstance(cursor, RecordCursor):
            raise TypeError("cursor must be a RecordCursor")
        cls._validate_aware_datetime(cursor.timestamp, "cursor.timestamp")
        if not isinstance(cursor.id, str):
            raise TypeError("cursor.id must be a string")
        if not cursor.id.strip():
            raise ValueError("cursor.id must not be empty")

    @staticmethod
    def _escape_like(value: str) -> str:
        return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")

    @staticmethod
    def _raise_if_lineage_cycle(seen_ids: set[str], record_id: str) -> None:
        if record_id in seen_ids:
            raise ValueError("persisted lineage contains a cycle")
        seen_ids.add(record_id)

    @staticmethod
    def _validate_time_bounds(start: datetime, end: datetime) -> None:
        CoreRecordReader._validate_aware_datetime(start, "start")
        CoreRecordReader._validate_aware_datetime(end, "end")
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
