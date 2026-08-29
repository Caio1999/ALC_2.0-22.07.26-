"""Small VERSION-01 source-adapter primitives.

This module intentionally has no I/O or persistence behavior.  Parsers use it
to keep source facts, the future V4 payload, and legacy reconciliation hints
together without moving source policy into ``src.core``.
"""

from __future__ import annotations

import hashlib
import json
import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Mapping, Sequence

from src.core.db_persister import (
    DBPersister,
    LegacyReconciliation,
    LegacyReconciliationKind,
    V4PersistRequest,
)
from src.core.versioning import IdentityMode, IdentityPolicy, InvariantFailureError, SourceCandidate


_UUID_NAMESPACE = uuid.UUID("d7d4d4e2-7b8b-4c4c-9ea8-5703c909dcb8")
_CHATGPT_LEGACY_DEFAULT_TITLE = "Conversa sem título"
_CHATGPT_LEGACY_DEFAULT_ROLE = "unknown"
_CHATGPT_LEGACY_ROLE_CONTENT_SEPARATOR = "\nContent: "


@dataclass(frozen=True)
class SourceAdapterRecord:
    """Deterministic source material for a later V4 persistence slice.

    ``legacy_source_id`` is evidence for a future source-specific
    reconciliation only.  It is deliberately not a claim of legacy-to-V4
    equivalence.
    """

    candidate: SourceCandidate
    record_data: Mapping[str, Any]
    legacy_source_id: str | None
    legacy_bridge_proven: bool = False
    legacy_reconciliation: LegacyReconciliation | None = None


LEGACY_RECORD_FACT_FIELDS = (
    "system_status",
    "type",
    "timestamp",
    "content",
    "entities",
    "events",
    "relations",
    "confidence",
)


def legacy_facts(
    record_data: Mapping[str, Any], *, fields: tuple[str, ...] = LEGACY_RECORD_FACT_FIELDS
) -> dict[str, Any]:
    """Expose only source-selected facts used to prove a legacy row match."""

    return {field: record_data[field] for field in fields}


def v4_persist_request(record: SourceAdapterRecord) -> V4PersistRequest:
    """Compose source-specific legacy evidence outside the parsers and DB core."""

    return V4PersistRequest(
        candidate=record.candidate,
        record_data=record.record_data,
        legacy_reconciliation=_legacy_reconciliation(record),
    )


def _legacy_reconciliation(record: SourceAdapterRecord) -> LegacyReconciliation | None:
    source = record.candidate.source
    if source == "daylio":
        return LegacyReconciliation(
            kind=LegacyReconciliationKind.IDENTITYLESS_EXACT_SLOT,
            legacy_source_id=record.legacy_source_id,
            record_facts=legacy_facts(record.record_data),
            scan_legacy_source=True,
        )
    if source == "googlekeep":
        return LegacyReconciliation(
            kind=LegacyReconciliationKind.BLOCK_UNPROVEN,
            legacy_source_id=record.legacy_source_id,
        )
    if source == "chatgpt":
        return _chatgpt_legacy_reconciliation(record)
    return None


def _chatgpt_legacy_reconciliation(record: SourceAdapterRecord) -> LegacyReconciliation | None:
    if record.candidate.identity.mode is not IdentityMode.LOGICAL:
        return None
    if not _chatgpt_full_f_is_reconstructible(record):
        return LegacyReconciliation(
            kind=LegacyReconciliationKind.BLOCK_UNPROVEN,
            legacy_source_id=record.legacy_source_id,
        )
    return LegacyReconciliation(
        kind=LegacyReconciliationKind.LOGICAL_TRANSITION,
        legacy_source_id=record.legacy_source_id,
        source_facts=dict(record.candidate.source_state),
        record_facts=legacy_facts(record.record_data),
        source_fact_extractor=_chatgpt_source_facts_from_legacy,
    )


def _chatgpt_full_f_is_reconstructible(record: SourceAdapterRecord) -> bool:
    facts = record.candidate.source_state
    conversation_id = facts.get("conversation_id")
    message_id = facts.get("message_id")
    title = facts.get("conversation_title")
    role = facts.get("message_role")
    content = facts.get("message_content")
    conversation_time = facts.get("conversation_create_time")
    message_time = facts.get("message_create_time")
    timestamp = record.record_data.get("timestamp")
    return (
        all(
            isinstance(value, str) and value
            for value in (conversation_id, message_id, title, role, content)
        )
        and title != _CHATGPT_LEGACY_DEFAULT_TITLE
        and role != _CHATGPT_LEGACY_DEFAULT_ROLE
        and _CHATGPT_LEGACY_ROLE_CONTENT_SEPARATOR not in role
        and ":" not in conversation_id
        and ":" not in message_id
        and isinstance(conversation_time, str)
        and conversation_time == message_time == timestamp
        and record.legacy_source_id == f"chatgpt:{conversation_id}:{message_id}"
    )


def _chatgpt_source_facts_from_legacy(
    legacy: Mapping[str, Any],
) -> Mapping[str, Any]:
    """Reconstruct the approved ChatGPT F only for the documented safe subset."""

    source_id = legacy["source_id"]
    if not isinstance(source_id, str):
        raise InvariantFailureError("legacy ChatGPT source_id is not textual")
    parts = source_id.split(":")
    if len(parts) != 3 or parts[0] != "chatgpt" or not all(parts[1:]):
        raise InvariantFailureError("legacy ChatGPT source_id cannot prove native IDs")

    content = legacy["content"]
    if not isinstance(content, Mapping):
        raise InvariantFailureError("legacy ChatGPT content cannot prove source facts")
    raw_text = content.get("raw_text")
    prefix = "Role: "
    separator = _CHATGPT_LEGACY_ROLE_CONTENT_SEPARATOR
    if (
        not isinstance(raw_text, str)
        or not raw_text.startswith(prefix)
        or raw_text.count(separator) != 1
    ):
        raise InvariantFailureError("legacy ChatGPT raw content cannot prove role/content")
    role, message_content = raw_text[len(prefix):].split(separator, 1)
    if not role or separator in role:
        raise InvariantFailureError("legacy ChatGPT role is empty")
    if role == _CHATGPT_LEGACY_DEFAULT_ROLE:
        raise InvariantFailureError("legacy ChatGPT role may be a parser default")

    entities = legacy["entities"]
    if not isinstance(entities, Sequence) or isinstance(entities, (str, bytes)):
        raise InvariantFailureError("legacy ChatGPT entities cannot prove title")
    topics = [
        entity
        for entity in entities
        if isinstance(entity, Mapping)
        and entity.get("type") == "CONCEPT"
        and isinstance(entity.get("attributes"), Mapping)
        and "conversation_id" in entity["attributes"]
    ]
    if len(topics) != 1 or not isinstance(topics[0].get("name"), str):
        raise InvariantFailureError("legacy ChatGPT title is not uniquely reconstructible")
    if topics[0]["name"] == _CHATGPT_LEGACY_DEFAULT_TITLE:
        raise InvariantFailureError("legacy ChatGPT title may be a parser default")
    if topics[0]["attributes"].get("conversation_id") != parts[1]:
        raise InvariantFailureError("legacy ChatGPT title is bound to another conversation")

    return {
        "conversation_id": parts[1],
        "conversation_title": topics[0]["name"],
        "conversation_create_time": legacy["timestamp"],
        "message_id": parts[2],
        "message_role": role,
        "message_content": message_content,
        "message_create_time": legacy["timestamp"],
    }


def deterministic_uuid(kind: str, factual_value: Mapping[str, Any]) -> str:
    """Create a reproducible payload UUID without making it source identity."""

    encoded = json.dumps(
        {"kind": kind, "value": factual_value},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return str(uuid.uuid5(_UUID_NAMESPACE, encoded))


def stable_id(*, namespace: str, value: Mapping[str, Any]) -> str:
    """Return a collision-safe deterministic textual identifier."""

    encoded = json.dumps(
        {"namespace": namespace, "value": value},
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return f"{namespace}:{hashlib.sha256(encoded).hexdigest()}"


def adapter_record(
    *,
    source: str,
    parser_version: str,
    source_state: Mapping[str, Any],
    identity: IdentityPolicy,
    record_data: Mapping[str, Any],
    legacy_source_id: str | None,
    legacy_reconciliation: LegacyReconciliation | None = None,
) -> SourceAdapterRecord:
    """Build a candidate from the actual V4 persistible payload projection."""

    # Reuse the V4 persister's projection rather than maintaining a parallel
    # source-adapter whitelist.  This only invokes a pure static helper and
    # never creates a database connection.
    record_state = DBPersister._persistible_record_state(record_data)
    return SourceAdapterRecord(
        candidate=SourceCandidate(
            source=source,
            parser_version=parser_version,
            source_state=dict(source_state),
            record_state=record_state,
            identity=identity,
        ),
        record_data=dict(record_data),
        legacy_source_id=legacy_source_id,
        legacy_reconciliation=legacy_reconciliation,
    )


def iso_timestamp(value: datetime) -> str:
    """Encode a supplied timestamp without consulting an execution clock."""

    return value.isoformat()
