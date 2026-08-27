"""Pure, deterministic primitives for G-MVP-VERSION-01.

This module deliberately has no database, parser-runtime, clock, UUID, or
CoreRecord dependencies.  It defines the values that a later persistence slice
will classify and write.

Future V4 DDL assumptions (not implemented here):
* UNIQUE (source, source_item_id, version) WHERE source_item_id IS NOT NULL;
* UNIQUE (previous_version_id);
* logical v1 has no predecessor or version_reason; logical v>1 has both;
* identityless rows are standalone v1 rows with no version_reason.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
from typing import TypeAlias


JsonValue: TypeAlias = (
    dict[str, "JsonValue"] | list["JsonValue"] | str | int | bool | None
)


class CanonicalJsonError(ValueError):
    """Raised when a payload is outside this module's strict JSON domain."""


class AmbiguousIdentitylessMultisetError(ValueError):
    """Raised when facts cannot safely assign multiset slots to record states."""


class InvariantFailureError(ValueError):
    """Raised when a logical candidate violates the approved versioning invariants."""


class IdentityMode(str, Enum):
    """Identity evidence available for one source candidate."""

    LOGICAL = "logical"
    NATIVE = "native"
    STRUCTURAL = "structural"
    MULTISET = "multiset"


class VersionDecisionKind(str, Enum):
    NEW_RECORD = "NEW_RECORD"
    NO_OP = "NO_OP"
    SOURCE_CHANGE = "SOURCE_CHANGE"
    PARSER_UPGRADE = "PARSER_UPGRADE"
    STOP = "STOP"


class VersionReason(str, Enum):
    SOURCE_CHANGE = "SOURCE_CHANGE"
    PARSER_UPGRADE = "PARSER_UPGRADE"


def _require_nonempty_text(value: str, name: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")


def _validate_json_value(value: object, path: str = "$") -> None:
    """Reject implicit JSON conversions and non-finite/non-JSON Python values."""
    if value is None or type(value) is str or type(value) is bool:
        return
    if type(value) is int:
        return
    if type(value) is list:
        for index, item in enumerate(value):
            _validate_json_value(item, f"{path}[{index}]")
        return
    if type(value) is dict:
        for key, item in value.items():
            if type(key) is not str:
                raise CanonicalJsonError(f"{path} contains a non-string object key")
            _validate_json_value(item, f"{path}.{key}")
        return
    raise CanonicalJsonError(
        f"{path} has unsupported canonical JSON value {type(value).__name__}"
    )


_FORBIDDEN_SOURCE_STATE_KEYS = frozenset(
    {
        "parser_version",
        "source_state_sha256",
        "record_state_sha256",
        "normalized_text",
        "ingestion_timestamp",
        "source_id",
        "source_occurrence_key",
        "created_at",
        "origin_file",
        "path",
        "filepath",
    }
)
_FORBIDDEN_RECORD_STATE_KEYS = frozenset(
    {
        "id",
        "source_id",
        "version",
        "previous_version_id",
        "version_reason",
        "parser_version",
        "source_state_sha256",
        "record_state_sha256",
        "ingestion_timestamp",
        "created_at",
        "source_occurrence_key",
        "entity_id",
        "event_id",
        "relation_id",
    }
)


def _reject_forbidden_keys(
    value: JsonValue, forbidden_keys: frozenset[str], path: str = "$"
) -> None:
    if type(value) is list:
        for index, item in enumerate(value):
            _reject_forbidden_keys(item, forbidden_keys, f"{path}[{index}]")
    elif type(value) is dict:
        for key, item in value.items():
            if key in forbidden_keys:
                raise CanonicalJsonError(f"{path}.{key} is excluded from this fingerprint")
            _reject_forbidden_keys(item, forbidden_keys, f"{path}.{key}")


def canonical_json_bytes(value: JsonValue) -> bytes:
    """Encode only explicit JSON values in the frozen VERSION-01 form."""
    _validate_json_value(value)
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def sha256_hex(payload: bytes) -> str:
    """Return a lowercase, 64-character SHA-256 digest."""
    if not isinstance(payload, bytes):
        raise TypeError("payload must be bytes")
    return sha256(payload).hexdigest()


def canonical_sha256(value: JsonValue) -> str:
    return sha256_hex(canonical_json_bytes(value))


@dataclass(frozen=True)
class IdentityPolicy:
    """The evidence-supported identity policy for a source candidate."""

    mode: IdentityMode
    policy_version: int = 1
    source_item_id: str | None = None
    locator: JsonValue = None

    def __post_init__(self) -> None:
        if (
            type(self.policy_version) is not int
            or self.policy_version < 1
        ):
            raise ValueError("policy_version must be a positive integer")

        if self.mode is IdentityMode.LOGICAL:
            _require_nonempty_text(self.source_item_id or "", "source_item_id")
            if self.locator is not None:
                raise ValueError("logical identity must not carry an occurrence locator")
            return

        if self.source_item_id is not None:
            raise ValueError("identityless policy must not carry source_item_id")
        if self.mode in (IdentityMode.NATIVE, IdentityMode.STRUCTURAL):
            if self.locator is None:
                raise ValueError(f"{self.mode.value} identity requires a locator")
            _validate_json_value(self.locator)
            _reject_forbidden_keys(self.locator, _FORBIDDEN_SOURCE_STATE_KEYS)
        elif self.mode is IdentityMode.MULTISET:
            if self.locator is not None:
                raise ValueError("multiset identity must not carry a locator")
        else:
            raise ValueError(f"unsupported identity mode: {self.mode!r}")


@dataclass(frozen=True)
class SourceCandidate:
    """Pure source facts and record templates before any CoreRecord is created."""

    source: str
    parser_version: str
    source_state: JsonValue
    record_state: JsonValue
    identity: IdentityPolicy

    def __post_init__(self) -> None:
        _require_nonempty_text(self.source, "source")
        _require_nonempty_text(self.parser_version, "parser_version")
        _validate_json_value(self.source_state)
        _validate_json_value(self.record_state)


@dataclass(frozen=True)
class MaterializedCandidate:
    """A candidate with deterministic state fingerprints and occurrence key."""

    candidate: SourceCandidate
    source_state_sha256: str
    record_state_sha256: str
    source_occurrence_key: str | None

    @property
    def source_item_id(self) -> str | None:
        return self.candidate.identity.source_item_id


@dataclass(frozen=True)
class VersionHead:
    """The minimum persisted state needed by the pure logical classifier."""

    id: str
    version: int
    source_state_sha256: str
    record_state_sha256: str
    parser_version: str

    def __post_init__(self) -> None:
        _require_nonempty_text(self.id, "head.id")
        if type(self.version) is not int or self.version < 1:
            raise ValueError("head.version must be a positive integer")
        for field_name in ("source_state_sha256", "record_state_sha256"):
            value = getattr(self, field_name)
            if not _is_sha256_hex(value):
                raise ValueError(f"head.{field_name} must be lowercase SHA-256 hex")
        _require_nonempty_text(self.parser_version, "head.parser_version")


@dataclass(frozen=True)
class VersionDecision:
    kind: VersionDecisionKind
    version: int | None
    previous_version_id: str | None
    version_reason: VersionReason | None
    source_id: str | None
    detail: str | None = None

    def __post_init__(self) -> None:
        if self.kind is VersionDecisionKind.NO_OP:
            if any(
                value is not None
                for value in (
                    self.version,
                    self.previous_version_id,
                    self.version_reason,
                    self.source_id,
                )
            ):
                raise ValueError("NO_OP must not materialize a version")
            if self.detail is not None:
                raise ValueError("NO_OP must not carry an invariant-failure detail")
            return
        if self.kind is VersionDecisionKind.STOP:
            raise ValueError("STOP must be represented by InvariantFailureError")

        if self.version is None or self.source_id is None:
            raise ValueError("an insert decision requires version and source_id")
        if type(self.version) is not int or self.version < 1:
            raise ValueError("insert version must be a positive built-in integer")
        if self.kind is VersionDecisionKind.NEW_RECORD:
            if self.version != 1:
                raise ValueError("NEW_RECORD must have version 1")
            if self.previous_version_id is not None or self.version_reason is not None:
                raise ValueError("NEW_RECORD must not have predecessor or version_reason")
            return
        if self.kind is VersionDecisionKind.SOURCE_CHANGE:
            if self.version < 2 or self.previous_version_id is None:
                raise ValueError("SOURCE_CHANGE requires version >= 2 and predecessor")
            if self.version_reason is not VersionReason.SOURCE_CHANGE:
                raise ValueError("SOURCE_CHANGE requires SOURCE_CHANGE version_reason")
            return
        if self.kind is VersionDecisionKind.PARSER_UPGRADE:
            if self.version < 2 or self.previous_version_id is None:
                raise ValueError("PARSER_UPGRADE requires version >= 2 and predecessor")
            if self.version_reason is not VersionReason.PARSER_UPGRADE:
                raise ValueError("PARSER_UPGRADE requires PARSER_UPGRADE version_reason")
            return
        raise ValueError(f"unsupported VersionDecision kind: {self.kind!r}")


def _is_sha256_hex(value: object) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def source_state_sha256(candidate: SourceCandidate) -> str:
    """Hash only factual source-owned state provided by the candidate."""
    _reject_forbidden_keys(candidate.source_state, _FORBIDDEN_SOURCE_STATE_KEYS)
    return canonical_sha256(candidate.source_state)


def record_state_sha256(candidate: SourceCandidate) -> str:
    """Hash the already-normalized persistible record template only."""
    _reject_forbidden_keys(candidate.record_state, _FORBIDDEN_RECORD_STATE_KEYS)
    return canonical_sha256(candidate.record_state)


def _occurrence_payload(
    source: str,
    policy_version: int,
    mode: IdentityMode,
    locator: JsonValue | None = None,
    source_state_hash: str | None = None,
    ordinal: int | None = None,
) -> JsonValue:
    payload: dict[str, JsonValue] = {
        "source": source,
        "policy_version": policy_version,
        "mode": mode.value,
    }
    if mode in (IdentityMode.NATIVE, IdentityMode.STRUCTURAL):
        payload["locator"] = locator
    elif mode is IdentityMode.MULTISET:
        payload["source_state_sha256"] = source_state_hash
        payload["ordinal"] = ordinal
    return payload


def source_occurrence_key(
    candidate: SourceCandidate,
    *,
    ordinal: int | None = None,
) -> str | None:
    """Derive the V4 occurrence key; logical candidates intentionally have none."""
    identity = candidate.identity
    if identity.mode is IdentityMode.LOGICAL:
        if ordinal is not None:
            raise ValueError("logical identity must not receive a multiset ordinal")
        return None

    if identity.mode in (IdentityMode.NATIVE, IdentityMode.STRUCTURAL):
        if ordinal is not None:
            raise ValueError("native/structural identity must not receive a multiset ordinal")
        payload = _occurrence_payload(
            candidate.source,
            identity.policy_version,
            identity.mode,
            locator=identity.locator,
        )
    else:
        if type(ordinal) is not int or ordinal < 1:
            raise ValueError("multiset ordinal must be an integer beginning at 1")
        payload = _occurrence_payload(
            candidate.source,
            identity.policy_version,
            identity.mode,
            source_state_hash=source_state_sha256(candidate),
            ordinal=ordinal,
        )
    return canonical_sha256(payload)


def materialize_candidate(
    candidate: SourceCandidate, *, ordinal: int | None = None
) -> MaterializedCandidate:
    """Attach fingerprints and the occurrence key without materializing a record."""
    return MaterializedCandidate(
        candidate=candidate,
        source_state_sha256=source_state_sha256(candidate),
        record_state_sha256=record_state_sha256(candidate),
        source_occurrence_key=source_occurrence_key(candidate, ordinal=ordinal),
    )


def materialize_snapshot(
    candidates: list[SourceCandidate],
) -> list[MaterializedCandidate]:
    """Materialize a snapshot without using a global row position.

    Multiset slots are allocated only within equal factual source-state groups.
    Equivalent duplicates are deliberately indistinguishable; reordering a
    snapshot therefore preserves the set of occurrence keys.
    """
    ordinals: dict[int, int] = {}
    groups: dict[tuple[str, int, str], list[int]] = {}

    for index, candidate in enumerate(candidates):
        identity = candidate.identity
        if identity.mode is IdentityMode.MULTISET:
            key = (
                candidate.source,
                identity.policy_version,
                source_state_sha256(candidate),
            )
            groups.setdefault(key, []).append(index)

    for indexes in groups.values():
        record_hashes = {record_state_sha256(candidates[index]) for index in indexes}
        if len(record_hashes) > 1:
            raise AmbiguousIdentitylessMultisetError(
                "same source state has multiple record states without a stable locator"
            )
        # Equal source and record state are indistinguishable.  The ordinal is
        # cardinality only, never a pairing selected from parser output.
        for ordinal, index in enumerate(indexes, start=1):
            ordinals[index] = ordinal

    return [
        materialize_candidate(candidate, ordinal=ordinals.get(index))
        for index, candidate in enumerate(candidates)
    ]


def v4_source_id(
    *,
    source: str,
    source_item_id: str | None,
    source_occurrence_key: str | None,
    version: int,
    source_state_hash: str,
    record_state_hash: str,
) -> str:
    """Build the frozen, globally singular deterministic V4 source identifier."""
    _require_nonempty_text(source, "source")
    if source_item_id is not None:
        _require_nonempty_text(source_item_id, "source_item_id")
    if source_occurrence_key is not None:
        _require_nonempty_text(source_occurrence_key, "source_occurrence_key")
    if type(version) is not int or version < 1:
        raise ValueError("version must be a positive integer")
    if not _is_sha256_hex(source_state_hash) or not _is_sha256_hex(record_state_hash):
        raise ValueError("state hashes must be lowercase SHA-256 hex")

    payload: JsonValue = {
        "policy_version": 1,
        "source": source,
        "source_item_id": source_item_id,
        "source_occurrence_key": source_occurrence_key,
        "version": version,
        "source_state_sha256": source_state_hash,
        "record_state_sha256": record_state_hash,
    }
    return f"alc:v1:{canonical_sha256(payload)}"


def _source_id_for(materialized: MaterializedCandidate, version: int) -> str:
    return v4_source_id(
        source=materialized.candidate.source,
        source_item_id=materialized.source_item_id,
        source_occurrence_key=materialized.source_occurrence_key,
        version=version,
        source_state_hash=materialized.source_state_sha256,
        record_state_hash=materialized.record_state_sha256,
    )


def classify_logical(
    materialized: MaterializedCandidate, head: VersionHead | None
) -> VersionDecision:
    """Classify a logical item against its current persisted head."""
    if materialized.candidate.identity.mode is not IdentityMode.LOGICAL:
        raise ValueError("classify_logical requires logical identity")

    if head is None:
        return VersionDecision(
            kind=VersionDecisionKind.NEW_RECORD,
            version=1,
            previous_version_id=None,
            version_reason=None,
            source_id=_source_id_for(materialized, 1),
        )

    source_same = materialized.source_state_sha256 == head.source_state_sha256
    record_same = materialized.record_state_sha256 == head.record_state_sha256
    if source_same and record_same:
        return VersionDecision(
            kind=VersionDecisionKind.NO_OP,
            version=None,
            previous_version_id=None,
            version_reason=None,
            source_id=None,
        )

    next_version = head.version + 1
    if not source_same:
        return VersionDecision(
            kind=VersionDecisionKind.SOURCE_CHANGE,
            version=next_version,
            previous_version_id=head.id,
            version_reason=VersionReason.SOURCE_CHANGE,
            source_id=_source_id_for(materialized, next_version),
        )
    if materialized.candidate.parser_version != head.parser_version:
        return VersionDecision(
            kind=VersionDecisionKind.PARSER_UPGRADE,
            version=next_version,
            previous_version_id=head.id,
            version_reason=VersionReason.PARSER_UPGRADE,
            source_id=_source_id_for(materialized, next_version),
        )
    raise InvariantFailureError(
        "source state is unchanged while record state diverges under the same parser"
    )


def classify_identityless(
    materialized: MaterializedCandidate,
    existing: MaterializedCandidate | None,
) -> VersionDecision:
    """Classify one identityless observation; it never receives a predecessor."""
    if materialized.candidate.identity.mode is IdentityMode.LOGICAL:
        raise ValueError("classify_identityless requires identityless policy")
    if materialized.source_occurrence_key is None:
        raise ValueError("identityless candidate requires source_occurrence_key")

    source_id = _source_id_for(materialized, 1)
    if existing is not None:
        existing_source_id = _source_id_for(existing, 1)
        if existing_source_id == source_id:
            if (
                existing.source_state_sha256 == materialized.source_state_sha256
                and existing.record_state_sha256 == materialized.record_state_sha256
            ):
                return VersionDecision(
                    kind=VersionDecisionKind.NO_OP,
                    version=None,
                    previous_version_id=None,
                    version_reason=None,
                    source_id=None,
                )
            raise InvariantFailureError(
                "same identityless source_id has incompatible fingerprints"
            )

    return VersionDecision(
        kind=VersionDecisionKind.NEW_RECORD,
        version=1,
        previous_version_id=None,
        version_reason=None,
        source_id=source_id,
    )
