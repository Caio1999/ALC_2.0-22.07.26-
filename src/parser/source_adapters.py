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
from typing import Any, Mapping

from src.core.db_persister import DBPersister
from src.core.versioning import IdentityPolicy, SourceCandidate


_UUID_NAMESPACE = uuid.UUID("d7d4d4e2-7b8b-4c4c-9ea8-5703c909dcb8")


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
    )


def iso_timestamp(value: datetime) -> str:
    """Encode a supplied timestamp without consulting an execution clock."""

    return value.isoformat()
