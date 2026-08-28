from __future__ import annotations

import hashlib
import json
import logging
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from src.core.schema_models import CoreRecord
from src.core.versioning import IdentityMode, IdentityPolicy
from src.parser.base import BaseParser
from src.parser.source_adapters import SourceAdapterRecord, adapter_record, iso_timestamp


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _KeepMaterial:
    source_state: dict[str, Any]
    raw_text: str
    normalized_text: str
    timestamp: datetime | None
    legacy_source_id: str


class GoogleKeepParser(BaseParser):
    """Google Keep Takeout parser with the BaseParser CoreRecord contract."""

    SOURCE_NAME = "googlekeep"
    PARSER_VERSION = "1.0.0"

    def parse(self, path: str) -> List[CoreRecord]:
        root = Path(path)
        if not root.exists():
            raise FileNotFoundError(f"Caminho não encontrado: {path}")

        records: list[CoreRecord] = []
        for json_path in sorted(root.rglob("*.json")):
            try:
                material = self._read_note(json_path)
            except json.JSONDecodeError:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)
                continue
            except Exception:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)
                continue
            if material is None:
                continue
            now = datetime.now(timezone.utc)
            records.append(
                CoreRecord.model_validate(
                    {
                        "id": str(uuid.uuid4()),
                        "source": self.SOURCE_NAME,
                        "source_id": material.legacy_source_id,
                        **self._record_data(
                            material,
                            timestamp=material.timestamp or now,
                            ingestion_timestamp=now,
                            origin_file=str(json_path),
                        ),
                    }
                )
            )
        return records

    def build_v4_records(
        self, path: str, *, ingestion_timestamp: datetime
    ) -> list[SourceAdapterRecord]:
        """Build identityless V4 material without using a filename as identity."""
        root = Path(path)
        if not root.exists():
            raise FileNotFoundError(f"Caminho não encontrado: {path}")

        adapted: list[SourceAdapterRecord] = []
        for json_path in sorted(root.rglob("*.json")):
            try:
                material = self._read_note(json_path)
            except json.JSONDecodeError:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)
                continue
            except Exception:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)
                continue
            if material is None:
                continue
            if material.timestamp is None:
                raise ValueError("Google Keep V4 material requires a source-derived timestamp")
            adapted.append(
                adapter_record(
                    source=self.SOURCE_NAME,
                    parser_version=self.PARSER_VERSION,
                    source_state=material.source_state,
                    identity=IdentityPolicy(mode=IdentityMode.MULTISET),
                    record_data=self._record_data(
                        material,
                        timestamp=material.timestamp,
                        ingestion_timestamp=ingestion_timestamp,
                        origin_file=None,
                    ),
                    legacy_source_id=material.legacy_source_id,
                )
            )
        return adapted

    def _read_note(self, json_path: Path) -> _KeepMaterial | None:
        with open(json_path, "r", encoding="utf-8") as handle:
            raw: Dict[str, Any] = json.load(handle)

        title = str(raw.get("title") or "").strip()
        text_content = str(raw.get("textContent") or "").strip()
        checklist = self._extract_checklist(raw.get("listContent") or [])
        parts = [part for part in (title, text_content, "\n".join(
            f"{'[x]' if item['is_checked'] else '[ ]'} {item['text']}"
            for item in checklist
        )) if part]
        raw_text = "\n\n".join(parts).strip()
        if not raw_text:
            logger.warning("Nota vazia ignorada: %s", json_path)
            return None

        created_usec = self._text_value(raw.get("createdTimestampUsec"))
        edited_usec = self._text_value(raw.get("userEditedTimestampUsec"))
        source_state = {
            "title": title,
            "text_content": text_content,
            "checklist": checklist,
            "created_timestamp_usec": created_usec,
            "user_edited_timestamp_usec": edited_usec,
            "labels": self._extract_labels(raw),
            "is_archived": bool(raw.get("isArchived", False)),
            "is_trashed": bool(raw.get("isTrashed", False)),
            "is_pinned": bool(raw.get("isPinned", False)),
            "color": self._text_value(raw.get("color")),
        }
        return _KeepMaterial(
            source_state=source_state,
            raw_text=raw_text,
            normalized_text=" ".join(raw_text.split()),
            timestamp=self._extract_timestamp(edited_usec or created_usec),
            legacy_source_id=self._build_source_id(raw, raw_text),
        )

    @staticmethod
    def _text_value(value: Any) -> str | None:
        if value is None:
            return None
        rendered = str(value).strip()
        return rendered or None

    @staticmethod
    def _extract_checklist(value: Any) -> list[dict[str, Any]]:
        if not isinstance(value, list):
            return []
        return [
            {"text": str(item.get("text") or "").strip(), "is_checked": bool(item.get("isChecked", False))}
            for item in value
            if isinstance(item, dict) and str(item.get("text") or "").strip()
        ]

    @staticmethod
    def _extract_labels(raw: Dict[str, Any]) -> list[str]:
        labels: list[str] = []
        for label in raw.get("labels") or []:
            if isinstance(label, str):
                cleaned = label.strip()
            elif isinstance(label, dict):
                cleaned = str(
                    label.get("name") or label.get("title") or label.get("label") or ""
                ).strip()
            else:
                cleaned = ""
            if cleaned:
                labels.append(cleaned)
        return labels

    @staticmethod
    def _extract_timestamp(usec: str | None) -> datetime | None:
        if usec is None:
            return None
        try:
            return datetime.fromtimestamp(int(usec) / 1_000_000, tz=timezone.utc)
        except (OverflowError, OSError, TypeError, ValueError):
            return None

    @classmethod
    def _build_source_id(cls, raw: Dict[str, Any], raw_text: str) -> str:
        """Historical Keep legacy identifier; not a V4 equivalence claim."""
        created = raw.get("createdTimestampUsec") or ""
        title = raw.get("title") or ""
        seed = f"{title}|{raw_text}|{created}"
        return f"{cls.SOURCE_NAME}:{hashlib.sha256(seed.encode('utf-8')).hexdigest()}"

    def _record_data(
        self,
        material: _KeepMaterial,
        *,
        timestamp: datetime,
        ingestion_timestamp: datetime,
        origin_file: str | None,
    ) -> dict[str, Any]:
        return {
            "schema_version": "1.1.0",
            "system_status": "active",
            "type": "NOTE",
            "timestamp": iso_timestamp(timestamp),
            "content": {
                "raw_text": material.raw_text,
                "normalized_text": material.normalized_text,
            },
            "entities": [],
            "events": [],
            "relations": [],
            "provenance": {
                "origin_system": self.SOURCE_NAME,
                "origin_file": origin_file,
                "ingestion_method": "google_takeout_json",
                "ingestion_timestamp": iso_timestamp(ingestion_timestamp),
                "parser_version": self.PARSER_VERSION,
            },
            "confidence": 1,
        }
