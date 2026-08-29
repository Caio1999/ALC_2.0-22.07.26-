"""
Script de ingestão do Google Keep (Google Takeout).

Uso:
python -m src.ingest_google_keep raw/google_keep/Keep
"""

from __future__ import annotations

import hashlib
import logging
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.db_connection import DBConnection
from src.core.db_persister import DBPersister
from src.core.schema_models import (
    AIProcessingContext,
    Content,
    CoreRecord,
    Provenance,
)
from src.parser.google_keep_parser import GoogleKeepParser
from src.parser.source_adapters import v4_persist_request

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)

UUID_NAMESPACE = uuid.UUID("12345678-1234-5678-1234-567812345678")


def _to_datetime(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            pass
    if isinstance(value, (int, float)):
        try:
            if value > 10_000_000_000:
                return datetime.fromtimestamp(value / 1_000_000)
            return datetime.fromtimestamp(value)
        except Exception:
            pass
    return datetime.now()


def _build_source_id(data: dict, metadata: dict) -> str:
    existing = data.get("source_id")
    if existing:
        return str(existing)

    title = str(data.get("title") or metadata.get("title") or "").strip()
    text = str(
        data.get("text")
        or data.get("textContent")
        or metadata.get("textContent")
        or ""
    ).strip()
    timestamp = str(data.get("timestamp") or metadata.get("timestamp") or "")
    origin_file = str(
        data.get("origin_file")
        or metadata.get("origin_file")
        or data.get("filepath")
        or ""
    ).strip()

    digest_input = f"{title}|{text}|{timestamp}|{origin_file}"
    digest = hashlib.sha256(digest_input.encode("utf-8")).hexdigest()
    return f"googlekeep:{digest}"


def _build_uuid_id(source_id: str) -> str:
    return str(uuid.uuid5(UUID_NAMESPACE, source_id))


def _normalize_content(data: dict, metadata: dict) -> Content:
    content = data.get("content", {})

    if isinstance(content, Content):
        return content

    raw_text = ""
    normalized_text = ""

    if isinstance(content, dict):
        raw_text = content.get("raw_text", "") or ""
        normalized_text = content.get("normalized_text", raw_text) or raw_text
    elif isinstance(content, str):
        raw_text = content
        normalized_text = content

    if not raw_text:
        title = str(data.get("title", "") or metadata.get("title", "")).strip()
        text = str(
            data.get("text")
            or data.get("textContent")
            or metadata.get("textContent")
            or ""
        ).strip()

        checklist_items = data.get("listContent") or metadata.get("listContent") or []
        checklist_lines = []
        if isinstance(checklist_items, list):
            for item in checklist_items:
                if isinstance(item, dict):
                    label = str(item.get("text", "") or "").strip()
                    if label:
                        mark = "[x]" if item.get("isChecked") else "[ ]"
                        checklist_lines.append(f"{mark} {label}")

        parts = [p for p in [title, text, "\n".join(checklist_lines)] if p]
        raw_text = "\n\n".join(parts).strip()
        normalized_text = raw_text

    return Content(
        raw_text=raw_text,
        normalized_text=normalized_text or raw_text,
    )


def _normalize_provenance(data: dict, metadata: dict) -> Provenance:
    provenance = data.get("provenance", {})

    if isinstance(provenance, Provenance):
        return provenance

    if not isinstance(provenance, dict):
        provenance = {}

    ai_ctx = provenance.get("ai_processing_context")
    normalized_ai_ctx = None
    if isinstance(ai_ctx, dict):
        normalized_ai_ctx = AIProcessingContext(
            model_or_service_used=ai_ctx.get("model_or_service_used"),
            operation_type=ai_ctx.get("operation_type"),
        )

    return Provenance(
        origin_system=provenance.get("origin_system", "googlekeep"),
        origin_file=provenance.get("origin_file")
        or metadata.get("origin_file")
        or data.get("filepath"),
        ingestion_method=provenance.get("ingestion_method", "google_takeout_json"),
        ingestion_timestamp=_to_datetime(
            provenance.get("ingestion_timestamp", datetime.now())
        ),
        parser_version=provenance.get("parser_version", "1.0.0"),
        ai_processing_context=normalized_ai_ctx,
    )


def _normalize_record(record: Any) -> CoreRecord:
    if isinstance(record, CoreRecord):
        return record

    if hasattr(record, "model_dump"):
        data = record.model_dump()
    elif isinstance(record, dict):
        data = record
    else:
        data = record.__dict__

    metadata = data.get("metadata", {}) or {}

    source_id = _build_source_id(data, metadata)
    record_id = data.get("id")

    if record_id:
        try:
            record_id = str(uuid.UUID(str(record_id)))
        except ValueError:
            record_id = _build_uuid_id(source_id)
    else:
        record_id = _build_uuid_id(source_id)

    timestamp_value = data.get("timestamp") or metadata.get("timestamp") or datetime.now()

    return CoreRecord(
        id=record_id,
        schema_version=data.get("schema_version", "1.1.0"),
        previous_version_id=data.get("previous_version_id"),
        system_status=data.get("system_status", "active"),
        type=data.get("type", "NOTE"),
        source=data.get("source", "googlekeep"),
        source_id=source_id,
        timestamp=_to_datetime(timestamp_value),
        content=_normalize_content(data, metadata),
        entities=data.get("entities", []),
        events=data.get("events", []),
        relations=data.get("relations", []),
        provenance=_normalize_provenance(data, metadata),
        confidence=float(data.get("confidence", 1.0)),
        version=int(data.get("version", 1)),
    )


def main(raw_path: str) -> None:
    logger.info("Iniciando ingestão do Google Keep a partir de: %s", raw_path)

    parser = GoogleKeepParser()
    adapted = parser.build_v4_records(
        raw_path, ingestion_timestamp=datetime.now(timezone.utc)
    )

    if not adapted:
        logger.warning("Nenhum registro extraído. Abortando ingestão.")
        return

    logger.info("Total de notas V4 extraídas do Keep: %d", len(adapted))

    try:
        with DBConnection() as db:
            persister = DBPersister(db)
            success = persister.persist_v4(
                [v4_persist_request(record) for record in adapted]
            )

        if success:
            logger.info("Ingestão do Google Keep concluída com sucesso.")
        else:
            logger.error("A ingestão do Google Keep falhou durante a persistência.")
            sys.exit(1)

    except Exception:
        logger.exception("Erro fatal durante a ingestão do Google Keep.")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python -m src.ingest_google_keep <caminho_para_raw_google_keep>")
        sys.exit(1)

    main(sys.argv[1])
