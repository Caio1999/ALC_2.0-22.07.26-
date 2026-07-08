from __future__ import annotations

import hashlib
import json
import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.parser.base import BaseParser

logger = logging.getLogger(__name__)


@dataclass
class SimpleKeepRecord:
    source: str
    source_id: str
    content: Dict[str, Any]
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[datetime] = None


class GoogleKeepParser(BaseParser):
    """
    Parser mínimo e resiliente para export do Google Keep via Google Takeout.

    Esta versão:
    - percorre recursivamente a pasta informada;
    - lê arquivos .json;
    - ignora notas vazias;
    - não quebra com JSON malformado;
    - gera source_id determinístico;
    - retorna objetos simples com atributos usados pelos testes.
    """

    SOURCE_NAME = "googlekeep"

    def parse(self, path: str) -> List[SimpleKeepRecord]:
        root = Path(path)

        if not root.exists():
            raise FileNotFoundError(f"Caminho não encontrado: {path}")

        json_files = sorted(root.rglob("*.json"))
        logger.info(
            "GoogleKeepParser: %d arquivos .json encontrados em %s",
            len(json_files),
            root,
        )

        records: List[SimpleKeepRecord] = []

        for json_path in json_files:
            try:
                record = self._parse_note(json_path)
                if record is not None:
                    records.append(record)
            except json.JSONDecodeError:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)
            except Exception:
                logger.exception("Falha ao processar nota do Keep: %s", json_path)

        logger.info("GoogleKeepParser: %d registros extraídos", len(records))
        return records

    def _parse_note(self, json_path: Path) -> Optional[SimpleKeepRecord]:
        with open(json_path, "r", encoding="utf-8") as f:
            raw: Dict[str, Any] = json.load(f)

        title = (raw.get("title") or "").strip()
        text_content = (raw.get("textContent") or "").strip()
        list_content = raw.get("listContent") or []

        checklist_lines: List[str] = []
        if isinstance(list_content, list):
            for item in list_content:
                if not isinstance(item, dict):
                    continue
                item_text = (item.get("text") or "").strip()
                if not item_text:
                    continue
                checked = bool(item.get("isChecked", False))
                prefix = "[x]" if checked else "[ ]"
                checklist_lines.append(f"{prefix} {item_text}")

        parts: List[str] = []
        if title:
            parts.append(title)
        if text_content:
            parts.append(text_content)
        if checklist_lines:
            parts.append("\n".join(checklist_lines))

        raw_text = "\n\n".join(parts).strip()

        if not raw_text:
            logger.warning("Nota vazia ignorada: %s", json_path)
            return None

        normalized_text = " ".join(raw_text.split())
        timestamp = self._extract_timestamp(raw)
        source_id = self._build_source_id(raw, raw_text)
        labels = self._extract_labels(raw)

        metadata = {
            "title": title or None,
            "labels": labels,
            "is_archived": bool(raw.get("isArchived", False)),
            "is_trashed": bool(raw.get("isTrashed", False)),
            "is_pinned": bool(raw.get("isPinned", False)),
            "color": raw.get("color"),
            "original_filename": json_path.name,
            "has_checklist": bool(checklist_lines),
        }

        content = {
            "raw_text": raw_text,
            "normalized_text": normalized_text,
        }

        return SimpleKeepRecord(
            source=self.SOURCE_NAME,
            source_id=source_id,
            content=content,
            metadata=metadata,
            timestamp=timestamp,
        )

    def _extract_labels(self, raw: Dict[str, Any]) -> List[str]:
        raw_labels = raw.get("labels") or []
        labels: List[str] = []

        if not isinstance(raw_labels, list):
            return labels

        for label in raw_labels:
            if isinstance(label, str):
                cleaned = label.strip()
                if cleaned:
                    labels.append(cleaned)
                continue

            if isinstance(label, dict):
                name = (
                    label.get("name")
                    or label.get("title")
                    or label.get("label")
                    or ""
                )
                cleaned = str(name).strip()
                if cleaned:
                    labels.append(cleaned)

        return labels

    def _extract_timestamp(self, raw: Dict[str, Any]) -> Optional[datetime]:
        usec = raw.get("userEditedTimestampUsec") or raw.get("createdTimestampUsec")
        if not usec:
            return None

        try:
            seconds = int(usec) / 1_000_000
            return datetime.fromtimestamp(seconds, tz=timezone.utc)
        except (ValueError, TypeError, OverflowError, OSError):
            logger.warning("Timestamp inválido em nota do Keep: %r", usec)
            return None

    def _build_source_id(self, raw: Dict[str, Any], raw_text: str) -> str:
        created = raw.get("createdTimestampUsec") or ""
        title = raw.get("title") or ""
        seed = f"{title}|{raw_text}|{created}"
        digest = hashlib.sha256(seed.encode("utf-8")).hexdigest()
        return f"{self.SOURCE_NAME}:{digest}"
