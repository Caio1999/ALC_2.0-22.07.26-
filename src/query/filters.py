"""Reusable ALC meta-technical noise filter and structural sanitization (P06)."""

from __future__ import annotations

import re
from typing import Any
from src.core.schema_models import CoreRecord, Content

ALC_META_TERMS = {
    "alc",
    "core_record",
    "corerecord",
    "corerecords",
    "flyway",
    "pgvector",
    "embedding_spec",
    "embedding_specs",
    "neo4j",
    "handoff",
    "blueprint",
    "roadmap",
    "pytest",
    "schema_models",
    "db_persister",
    "semantic_record_reader",
    "alc_workspace",
    "congelado",
    "gate",
    "mvp",
}


def is_alc_meta_noise(record: CoreRecord | dict | Any) -> bool:
    """Determine deterministically if a record represents ALC meta-technical noise."""
    text = ""
    source = ""
    if isinstance(record, CoreRecord):
        source = getattr(record, "source", "") or ""
        if record.content:
            text = f"{record.content.normalized_text} {record.content.raw_text}"
    elif isinstance(record, dict):
        source = record.get("source", "") or ""
        content = record.get("content", {})
        if isinstance(content, dict):
            text = f"{content.get('normalized_text', '')} {content.get('raw_text', '')}"
        elif isinstance(content, str):
            text = content
    else:
        text = str(record)

    lower_text = text.lower()
    words = set(re.findall(r"[a-z0-9_-]{3,}", lower_text))

    if words & ALC_META_TERMS:
        return True

    dev_patterns = [
        r"\bpytest\b",
        r"\bpython\s+-m\s+pytest\b",
        r"\bgit\s+status\b",
        r"\bgit\s+commit\b",
        r"\bflyway\s+migration\b",
        r"\bneo4j\s+driver\b",
        r"\bpostgres_connection\b",
        r"\bsemantic_record_reader\b",
    ]
    for pat in dev_patterns:
        if re.search(pat, lower_text):
            return True

    return False


def sanitize_export_artifacts(text: str) -> str:
    """Sanitize export artifacts, structural metadata, reasoning recaps, and null parts from text."""
    if not text:
        return ""

    cleaned = text

    cleaned = re.sub(r"(?i)\breasoning_recap\b\s*[:=]\s*", "", cleaned)
    cleaned = re.sub(r"(?i)\bpensou\b\s*[:=]\s*", "", cleaned)
    cleaned = re.sub(r"(?i)\bthought\b\s*[:=]\s*", "", cleaned)

    artifact_prefixes = [
        r"\bactivity\b\s*[:=]\s*\S+",
        r"\bmood\b\s*[:=]\s*\S+",
        r"\bdate\b\s*[:=]\s*\S+",
        r"\btime\b\s*[:=]\s*\S+",
        r"\bfull_date\b\s*[:=]\s*\S+",
        r"\bweekday\b\s*[:=]\s*\S+",
        r"\bnote\b\s*[:=]\s*",
        r"\bnotes\b\s*[:=]\s*",
        r"\bparts\b\s*[:=]\s*null\b",
        r"\btext\b\s*[:=]\s*null\b",
        r"\bnull\b",
    ]
    for pat in artifact_prefixes:
        cleaned = re.sub(pat, "", cleaned, flags=re.IGNORECASE)

    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def filter_and_sanitize_records(
    records: list[CoreRecord],
    *,
    exclude_meta_noise: bool = False,
    sanitize_text: bool = False,
) -> tuple[list[CoreRecord], dict[str, Any]]:
    """Filter out ALC meta noise and optionally sanitize record texts, returning records and audit metadata."""
    filtered_records: list[CoreRecord] = []
    meta_noise_filtered_count = 0
    meta_noise_reasons: dict[str, int] = {}
    sanitized_count = 0

    for rec in records:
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

        filtered_records.append(target_rec)

    metrics = {
        "meta_noise_filtered_count": meta_noise_filtered_count,
        "meta_noise_reasons": meta_noise_reasons,
        "sanitized_record_count": sanitized_count,
    }
    return filtered_records, metrics
