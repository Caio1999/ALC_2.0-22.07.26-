"""Factual application service for the Explorer boundary."""

import base64
import binascii
import json
from dataclasses import dataclass
from datetime import datetime

from src.core.schema_models import CoreRecord
from src.query.core_record_reader import CoreRecordReader, RecordCursor, RecordPage


@dataclass(frozen=True)
class SourceCount:
    source: str
    count: int


@dataclass(frozen=True)
class ExplorerOverview:
    total_records: int
    source_counts: tuple[SourceCount, ...]
    earliest_timestamp: datetime | None
    latest_timestamp: datetime | None


@dataclass(frozen=True)
class BrowseRequest:
    source: str | None = None
    start: datetime | None = None
    end: datetime | None = None
    text: str | None = None
    page_size: int = 50
    cursor: str | None = None


@dataclass(frozen=True)
class BrowseResponse:
    records: list[CoreRecord]
    next_cursor: str | None


@dataclass(frozen=True)
class RecordDetail:
    record: CoreRecord
    lineage: tuple[CoreRecord, ...]


class ExplorerReadService:
    """Composes factual reads; query construction remains in CoreRecordReader."""

    def __init__(self, reader: CoreRecordReader):
        self._reader = reader

    def get_overview(self) -> ExplorerOverview:
        earliest_timestamp, latest_timestamp = self._reader.get_time_bounds()
        source_counts = tuple(
            SourceCount(source=source, count=count)
            for source, count in self._reader.count_by_source()
        )
        return ExplorerOverview(
            total_records=self._reader.count_records(),
            source_counts=source_counts,
            earliest_timestamp=earliest_timestamp,
            latest_timestamp=latest_timestamp,
        )

    def browse_records(self, request: BrowseRequest) -> BrowseResponse:
        if not isinstance(request, BrowseRequest):
            raise TypeError("request must be a BrowseRequest")
        cursor = self._decode_cursor(request.cursor) if request.cursor is not None else None
        page: RecordPage = self._reader.list_records(
            source=request.source,
            start=request.start,
            end=request.end,
            text=request.text,
            page_size=request.page_size,
            cursor=cursor,
        )
        return BrowseResponse(
            records=page.records,
            next_cursor=self._encode_cursor(page.next_cursor)
            if page.next_cursor is not None
            else None,
        )

    def get_record_detail(self, record_id: str) -> RecordDetail | None:
        """Read a record and only its persisted lineage, if any."""
        return self._detail_from_record(self._reader.get_by_id(record_id))

    def get_record_detail_by_source_id(self, source_id: str) -> RecordDetail | None:
        """Read a record by source identifier and only its persisted lineage."""
        return self._detail_from_record(self._reader.get_by_source_id(source_id))

    def _detail_from_record(self, record: CoreRecord | None) -> RecordDetail | None:
        if record is None:
            return None
        lineage = tuple(self._reader.get_lineage(record.id))
        if len(lineage) == 1 and lineage[0].id == record.id:
            lineage = ()
        return RecordDetail(record=record, lineage=lineage)

    @staticmethod
    def _encode_cursor(cursor: RecordCursor) -> str:
        ExplorerReadService._validate_cursor(cursor)
        payload = json.dumps(
            {"v": 1, "timestamp": cursor.timestamp.isoformat(), "id": cursor.id},
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
        return base64.urlsafe_b64encode(payload).rstrip(b"=").decode("ascii")

    @staticmethod
    def _decode_cursor(token: str) -> RecordCursor:
        if not isinstance(token, str) or not token:
            raise ValueError("cursor token must be a non-empty string")
        try:
            padded = token + "=" * (-len(token) % 4)
            payload = base64.b64decode(padded.encode("ascii"), altchars=b"-_", validate=True)
        except (UnicodeEncodeError, binascii.Error, ValueError) as error:
            raise ValueError("cursor token has invalid base64") from error
        try:
            data = json.loads(payload.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ValueError("cursor token has invalid JSON") from error
        if not isinstance(data, dict) or set(data) != {"v", "timestamp", "id"}:
            raise ValueError("cursor token has an invalid structure")
        if data["v"] != 1:
            raise ValueError("cursor token has an unsupported version")
        timestamp_value = data["timestamp"]
        if not isinstance(timestamp_value, str):
            raise ValueError("cursor token has an invalid timestamp")
        try:
            timestamp = datetime.fromisoformat(timestamp_value)
        except ValueError as error:
            raise ValueError("cursor token has an invalid timestamp") from error
        cursor = RecordCursor(timestamp=timestamp, id=data["id"])
        ExplorerReadService._validate_cursor(cursor)
        return cursor

    @staticmethod
    def _validate_cursor(cursor: RecordCursor) -> None:
        if not isinstance(cursor, RecordCursor):
            raise ValueError("cursor token has an invalid structure")
        if cursor.timestamp.tzinfo is None or cursor.timestamp.utcoffset() is None:
            raise ValueError("cursor timestamp must be timezone-aware")
        if not isinstance(cursor.id, str) or not cursor.id.strip():
            raise ValueError("cursor id must be a non-empty string")
