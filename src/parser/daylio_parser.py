from __future__ import annotations

import hashlib
import re
import uuid
import csv
from dataclasses import dataclass
from datetime import datetime
from typing import Any, List, Optional

import pandas as pd

from src.core.schema_models import CoreRecord
from src.core.versioning import IdentityMode, IdentityPolicy
from src.parser.base import BaseParser
from src.parser.source_adapters import (
    SourceAdapterRecord,
    adapter_record,
    deterministic_uuid,
    iso_timestamp,
)


@dataclass(frozen=True)
class _DaylioMaterial:
    source_state: dict[str, Any]
    raw_text: str
    normalized_text: str
    activities: list[str]
    timestamp: datetime | None
    system_status: str
    legacy_source_id: str


class DaylioParser(BaseParser):
    COLUMN_ALIASES = {
        "date": frozenset({"date", "full_date", "day", "data"}),
        "mood": frozenset({"mood", "mood_score", "humor"}),
        "note": frozenset({"note", "notes", "text", "comment", "observacao"}),
    }
    PARSER_VERSION = "0.3.0"

    @staticmethod
    def _normalize_header(value: object) -> str:
        normalized = re.sub(r"[\s-]+", "_", str(value).strip().casefold())
        return normalized.strip("_")

    def _find_column(self, df: pd.DataFrame, semantic_field: str) -> Optional[str]:
        aliases = self.COLUMN_ALIASES[semantic_field]
        matches = [
            column
            for column in df.columns
            if self._normalize_header(column) in aliases
        ]
        if len(matches) > 1:
            raise ValueError(
                f"Daylio ambiguous {semantic_field} columns: {', '.join(map(str, matches))}"
            )
        return matches[0] if matches else None

    @staticmethod
    def _normalize_text(text: str) -> str:
        return re.sub(r"\s+", " ", str(text)).strip()

    @staticmethod
    def _build_source_id(row: dict, raw_text: str) -> str:
        """Historical Daylio legacy identifier; not a V4 identity claim."""
        content_hash = hashlib.md5(raw_text.encode("utf-8")).hexdigest()
        date_val = row.get("date", "")
        return f"daylio:{date_val}:{content_hash[:8]}"

    def _validate_raw_header(self, path: str) -> None:
        """Reject normalized duplicate source headers before pandas can mangle them."""
        try:
            with open(path, "r", encoding="utf-8-sig", newline="") as handle:
                header = next(csv.reader(handle), None)
        except Exception:
            return
        if header is None:
            return

        normalized_headers = [self._normalize_header(column) for column in header]
        if len(normalized_headers) != len(set(normalized_headers)):
            raise ValueError("Daylio duplicate normalized CSV header")

    def _read_dataframe(self, path: str) -> pd.DataFrame | None:
        self._validate_raw_header(path)
        try:
            return pd.read_csv(path)
        except Exception:
            return None

    @staticmethod
    def _source_timestamp(date_str: str) -> datetime | None:
        if not date_str:
            return None
        try:
            parsed = pd.to_datetime(date_str)
        except Exception:
            return None
        if isinstance(parsed, pd.Timestamp):
            return parsed.to_pydatetime()
        return parsed

    def _materials(self, df: pd.DataFrame) -> list[_DaylioMaterial]:
        if df.empty:
            return []

        date_col = self._find_column(df, "date")
        mood_col = self._find_column(df, "mood")
        note_col = self._find_column(df, "note")
        reserved_cols = {column for column in (date_col, mood_col, note_col) if column}
        activity_cols = sorted(
            (column for column in df.columns if column not in reserved_cols),
            key=lambda column: (self._normalize_header(column), str(column)),
        )

        materials: list[_DaylioMaterial] = []
        for _, row in df.iterrows():
            date_str = (
                str(row[date_col])
                if date_col and pd.notna(row.get(date_col))
                else ""
            )
            mood_val = (
                str(row[mood_col])
                if mood_col and pd.notna(row.get(mood_col))
                else ""
            )
            note_val = (
                str(row[note_col])
                if note_col and pd.notna(row.get(note_col))
                else ""
            )
            activities = [
                str(row.get(column)).strip()
                for column in activity_cols
                if pd.notna(row.get(column)) and str(row.get(column)).strip()
            ]

            raw_parts = []
            if date_str:
                raw_parts.append(f"Date: {date_str}")
            if mood_val:
                raw_parts.append(f"Mood: {mood_val}")
            if note_val:
                raw_parts.append(f"Note: {note_val}")
            raw_parts.extend(f"Activity: {activity}" for activity in activities)
            raw_text = "\n".join(raw_parts)
            timestamp = self._source_timestamp(date_str)

            materials.append(
                _DaylioMaterial(
                    source_state={
                        "date": date_str,
                        "mood": mood_val,
                        "note": note_val,
                        "activities": activities,
                    },
                    raw_text=raw_text,
                    normalized_text=self._normalize_text(raw_text),
                    activities=activities,
                    timestamp=timestamp,
                    system_status="active" if timestamp is not None else "quarantine",
                    legacy_source_id=self._build_source_id(row.to_dict(), raw_text),
                )
            )
        return materials

    @staticmethod
    def _events(material: _DaylioMaterial) -> list[dict[str, Any]]:
        if material.timestamp is None:
            return []
        return [
            {
                "event_id": deterministic_uuid(
                    "daylio-activity-event",
                    {
                        "source_state": material.source_state,
                        "activity": activity,
                        "activity_index": activity_index,
                    },
                ),
                "type": "BEHAVIOR",
                "start_time": iso_timestamp(material.timestamp),
                "end_time": None,
                "participants": [],
                "related_entities": [],
                "description": activity,
                "confidence": 1,
            }
            for activity_index, activity in enumerate(material.activities)
        ]

    def _record_data(
        self,
        material: _DaylioMaterial,
        *,
        timestamp: datetime,
        ingestion_timestamp: datetime,
        origin_file: str | None,
    ) -> dict[str, Any]:
        return {
            "schema_version": "1.1.0",
            "system_status": material.system_status,
            "type": "observation",
            "timestamp": iso_timestamp(timestamp),
            "content": {
                "raw_text": material.raw_text,
                "normalized_text": material.normalized_text,
            },
            "entities": [],
            "events": self._events(material),
            "relations": [],
            "provenance": {
                "origin_system": "daylio",
                "origin_file": origin_file,
                "ingestion_method": "manual_upload",
                "ingestion_timestamp": iso_timestamp(ingestion_timestamp),
                "parser_version": self.PARSER_VERSION,
            },
            "confidence": 1 if material.system_status == "active" else "0.5",
        }

    def parse(self, path: str) -> List[CoreRecord]:
        df = self._read_dataframe(path)
        if df is None:
            return []
        now = datetime.now()
        records: list[CoreRecord] = []
        for material in self._materials(df):
            payload = self._record_data(
                material,
                timestamp=material.timestamp or now,
                ingestion_timestamp=now,
                origin_file=path,
            )
            records.append(
                CoreRecord.model_validate(
                    {
                        "id": str(uuid.uuid4()),
                        "source": "daylio",
                        "source_id": material.legacy_source_id,
                        **payload,
                    }
                )
            )
        return records

    def build_v4_records(
        self, path: str, *, ingestion_timestamp: datetime
    ) -> list[SourceAdapterRecord]:
        """Build V4 material without consulting an execution clock."""
        df = self._read_dataframe(path)
        if df is None:
            return []
        adapted: list[SourceAdapterRecord] = []
        for material in self._materials(df):
            if material.timestamp is None:
                raise ValueError("Daylio V4 material requires a source-derived date")
            payload = self._record_data(
                material,
                timestamp=material.timestamp,
                ingestion_timestamp=ingestion_timestamp,
                origin_file=None,
            )
            adapted.append(
                adapter_record(
                    source="daylio",
                    parser_version=self.PARSER_VERSION,
                    source_state=material.source_state,
                    identity=IdentityPolicy(mode=IdentityMode.MULTISET),
                    record_data=payload,
                    legacy_source_id=material.legacy_source_id,
                )
            )
        return adapted
