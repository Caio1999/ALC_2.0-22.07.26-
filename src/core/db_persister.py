import json
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from enum import Enum
from math import isfinite
from typing import Any, Callable, List, Sequence

from src.core.schema_models import CoreRecord
from src.core.db_connection import DBConnection
from src.core.versioning import (
    _FORBIDDEN_RECORD_STATE_KEYS,
    IdentityMode,
    InvariantFailureError,
    MaterializedCandidate,
    SourceCandidate,
    VersionDecision,
    VersionDecisionKind,
    VersionHead,
    VersionReason,
    classify_identityless,
    classify_logical,
    materialize_snapshot,
    record_state_sha256,
    v4_source_id,
)


class LegacyReconciliationKind(str, Enum):
    """Source-adjudicated legacy outcomes the persister may validate."""

    IDENTITYLESS_EXACT_SLOT = "IDENTITYLESS_EXACT_SLOT"
    LOGICAL_TRANSITION = "LOGICAL_TRANSITION"
    BLOCK_UNPROVEN = "BLOCK_UNPROVEN"


@dataclass(frozen=True)
class LegacyReconciliation:
    """Minimal generic evidence supplied by a source-specific adapter.

    The persister compares the declared projections with a legacy row, but it
    never derives source identity or those projections itself.
    """

    kind: LegacyReconciliationKind
    legacy_source_id: str | None
    source_facts: Mapping[str, Any] | None = None
    record_facts: Mapping[str, Any] | None = None
    scan_legacy_source: bool = False
    source_fact_extractor: Callable[[Mapping[str, Any]], Mapping[str, Any]] | None = None


@dataclass(frozen=True)
class V4PersistRequest:
    """Candidate facts plus the payload to validate and materialize."""

    candidate: SourceCandidate
    record_data: Mapping[str, Any]
    legacy_reconciliation: LegacyReconciliation | None = None


class DBPersister:
    """Persiste CoreRecords no PostgreSQL e Neo4j com rollback e idempotência."""

    _PERSISTIBLE_RECORD_FIELDS = (
        "schema_version",
        "system_status",
        "type",
        "timestamp",
        "content",
        "entities",
        "events",
        "relations",
        "provenance",
        "confidence",
    )

    def __init__(self, db: DBConnection):
        self.db = db
        self.postgres = db.connect_postgres()
        self.neo4j = db.connect_neo4j()

    def persist(self, records: List[CoreRecord]) -> bool:
        postgres_cursor = self.postgres.cursor()
        neo4j_session = self.neo4j.session()
        inserted_count = 0
        skipped_count = 0
        inserted_records: List[CoreRecord] = []

        try:
            # 1. Insere no PostgreSQL com ON CONFLICT
            for rec in records:
                content_json = json.dumps(rec.content.model_dump(mode="json"))
                entities_json = json.dumps([e.model_dump(mode="json") for e in rec.entities])
                events_json = json.dumps([e.model_dump(mode="json") for e in rec.events])
                relations_json = json.dumps([r.model_dump(mode="json") for r in rec.relations])
                provenance_json = json.dumps(rec.provenance.model_dump(mode="json"))

                postgres_cursor.execute(
                    """
                    INSERT INTO core_records (
                        id, schema_version, previous_version_id, system_status,
                        type, source, source_id, timestamp, content, entities,
                        events, relations, provenance, confidence, version
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (source_id) DO NOTHING
                    """,
                    (
                        rec.id,
                        rec.schema_version,
                        rec.previous_version_id,
                        rec.system_status,
                        rec.type,
                        rec.source,
                        rec.source_id,
                        rec.timestamp,
                        content_json,
                        entities_json,
                        events_json,
                        relations_json,
                        provenance_json,
                        rec.confidence,
                        rec.version,
                    ),
                )

                if postgres_cursor.rowcount == 1:
                    inserted_count += 1
                    inserted_records.append(rec)
                else:
                    skipped_count += 1

            # 2. Projeta no Neo4j somente o que foi inserido nesta operação
            for rec in inserted_records:
                neo4j_session.run(
                    """
                    MERGE (cr:CoreRecord {id: $id})
                    ON CREATE SET cr.type = $type, cr.source = $source,
                                  cr.timestamp = $timestamp, cr.confidence = $confidence
                    """,
                    id=rec.id,
                    type=rec.type,
                    source=rec.source,
                    timestamp=rec.timestamp.isoformat(),
                    confidence=rec.confidence,
                )

                for ent in rec.entities:
                    neo4j_session.run(
                        """
                        MERGE (e:Entity {id: $id})
                        ON CREATE SET e.type = $type, e.name = $name,
                                      e.attributes = $attributes,
                                      e.confidence = $confidence
                        """,
                        id=ent.entity_id,
                        type=ent.type,
                        name=ent.name,
                        attributes=json.dumps(ent.attributes),
                        confidence=ent.confidence,
                    )
                    neo4j_session.run(
                        """
                        MATCH (cr:CoreRecord {id: $record_id})
                        MATCH (e:Entity {id: $entity_id})
                        MERGE (e)-[:MENTIONED_IN]->(cr)
                        """,
                        record_id=rec.id,
                        entity_id=ent.entity_id,
                    )

                for evt in rec.events:
                    neo4j_session.run(
                        """
                        MERGE (ev:Event {id: $id})
                        ON CREATE SET ev.type = $type, ev.start_time = $start_time,
                                      ev.description = $description, ev.confidence = $confidence
                        """,
                        id=evt.event_id,
                        type=evt.type,
                        start_time=evt.start_time.isoformat(),
                        description=evt.description,
                        confidence=evt.confidence,
                    )
                    neo4j_session.run(
                        """
                        MATCH (ev:Event {id: $event_id})
                        MATCH (cr:CoreRecord {id: $record_id})
                        MERGE (ev)-[:PART_OF]->(cr)
                        """,
                        event_id=evt.event_id,
                        record_id=rec.id,
                    )

            self.postgres.commit()
            print(f"[OK] {inserted_count} registros inseridos, {skipped_count} duplicados ignorados.")
            return True

        except Exception as e:
            self.postgres.rollback()
            print(f"[ERRO] Erro na persistência: {e}. Rollback realizado.")
            return False

        finally:
            postgres_cursor.close()
            neo4j_session.close()

    def persist_v4(self, requests: List[V4PersistRequest]) -> bool:
        """Classifica e persiste candidatos V4 sem materializar UUID em NO_OP."""
        postgres_cursor = self.postgres.cursor()
        neo4j_session = self.neo4j.session()
        inserted_records: List[CoreRecord] = []
        skipped_count = 0
        claimed_legacy_ids: set[str] = set()

        try:
            materialized = materialize_snapshot(
                [request.candidate for request in requests]
            )
            self._validate_identityless_snapshot(materialized)
            for request, candidate in zip(requests, materialized, strict=True):
                self._validate_v4_record_state(request, candidate)
                decision = self._classify_v4(postgres_cursor, candidate)
                decision = self._reconcile_legacy(
                    postgres_cursor,
                    candidate,
                    decision,
                    request.legacy_reconciliation,
                    claimed_legacy_ids,
                )
                if decision.kind is VersionDecisionKind.NO_OP:
                    skipped_count += 1
                    continue

                if self._ensure_source_id_absent(
                    postgres_cursor, candidate, decision
                ):
                    skipped_count += 1
                    continue
                record = self._materialize_v4_record(request, candidate, decision)
                self._insert_v4_record(postgres_cursor, record)

                if postgres_cursor.rowcount == 1:
                    inserted_records.append(record)
                else:
                    self._verify_source_id_conflict(
                        postgres_cursor, candidate, decision
                    )
                    skipped_count += 1

            self._project_v4_records(neo4j_session, inserted_records)
            self.postgres.commit()
            print(
                f"[OK] {len(inserted_records)} registros V4 inseridos, "
                f"{skipped_count} NO_OP."
            )
            return True
        except InvariantFailureError:
            self.postgres.rollback()
            raise
        except Exception as e:
            self.postgres.rollback()
            print(f"[ERRO] Erro na persistência V4: {e}. Rollback realizado.")
            return False
        finally:
            postgres_cursor.close()
            neo4j_session.close()

    @staticmethod
    def _validate_identityless_snapshot(
        materialized: Sequence[MaterializedCandidate],
    ) -> None:
        """Reject indistinguishable identityless facts with conflicting R."""

        record_hashes_by_fingerprint: dict[tuple[str, str], set[str]] = {}
        for candidate in materialized:
            if candidate.candidate.identity.mode is IdentityMode.LOGICAL:
                continue
            key = (candidate.candidate.source, candidate.source_state_sha256)
            record_hashes_by_fingerprint.setdefault(key, set()).add(
                candidate.record_state_sha256
            )
        if any(len(record_hashes) > 1 for record_hashes in record_hashes_by_fingerprint.values()):
            raise InvariantFailureError(
                "identityless snapshot has equal source facts with incompatible record states"
            )

    @staticmethod
    def _classify_v4(postgres_cursor, candidate: MaterializedCandidate) -> VersionDecision:
        if candidate.candidate.identity.mode is IdentityMode.LOGICAL:
            postgres_cursor.execute(
                """
                SELECT
                    id, version, source_state_sha256, record_state_sha256,
                    provenance ->> 'parser_version'
                FROM core_records
                WHERE source = %s AND source_item_id = %s
                ORDER BY version DESC
                LIMIT 1
                """,
                (candidate.candidate.source, candidate.source_item_id),
            )
            row = postgres_cursor.fetchone()
            head = None
            if row is not None:
                try:
                    head = VersionHead(
                        **DBPersister._row_values(
                            row,
                            (
                                "id",
                                "version",
                                "source_state_sha256",
                                "record_state_sha256",
                                "parser_version",
                            ),
                        )
                    )
                except (KeyError, TypeError, ValueError) as error:
                    raise InvariantFailureError(
                        "persisted V4 logical head is invalid"
                    ) from error
            return classify_logical(candidate, head)

        decision = classify_identityless(candidate, None)
        postgres_cursor.execute(
            """
            SELECT
                source, source_item_id, source_occurrence_key,
                source_state_sha256, record_state_sha256, version,
                previous_version_id, version_reason,
                provenance ->> 'parser_version'
            FROM core_records
            WHERE source_id = %s
            """,
            (decision.source_id,),
        )
        row = postgres_cursor.fetchone()
        if row is None:
            return decision
        DBPersister._assert_compatible_row(candidate, decision, row)
        return classify_identityless(candidate, candidate)

    @staticmethod
    def _reconcile_legacy(
        postgres_cursor,
        candidate: MaterializedCandidate,
        decision: VersionDecision,
        reconciliation: LegacyReconciliation | None,
        claimed_legacy_ids: set[str],
    ) -> VersionDecision:
        """Validate a source-provided legacy proof before a first V4 INSERT."""

        if reconciliation is None or decision.kind is not VersionDecisionKind.NEW_RECORD:
            return decision
        if not reconciliation.scan_legacy_source and not reconciliation.legacy_source_id:
            raise InvariantFailureError("legacy reconciliation requires a source_id")

        rows = (
            DBPersister._select_legacy_source_rows(
                postgres_cursor, candidate.candidate.source
            )
            if reconciliation.scan_legacy_source
            else [
                DBPersister._select_legacy_source_id(
                    postgres_cursor, reconciliation.legacy_source_id
                )
            ]
        )
        rows = [row for row in rows if row is not None]
        if not rows:
            return decision

        if reconciliation.kind is LegacyReconciliationKind.BLOCK_UNPROVEN:
            raise InvariantFailureError(
                "legacy row exists but no source-specific reconciliation was proven"
            )

        if reconciliation.kind is LegacyReconciliationKind.IDENTITYLESS_EXACT_SLOT:
            if candidate.candidate.identity.mode is IdentityMode.LOGICAL:
                raise InvariantFailureError(
                    "identityless legacy reconciliation cannot carry logical lineage"
                )
            matching_legacy_ids: list[str] = []
            for row in rows:
                legacy = DBPersister._legacy_row_values(row)
                DBPersister._assert_legacy_row_shape(candidate, legacy, reconciliation)
                facts_match = DBPersister._legacy_facts_match(
                    legacy, reconciliation.record_facts
                )
                if facts_match:
                    matching_legacy_ids.append(legacy["id"])
                elif legacy["source_id"] == reconciliation.legacy_source_id:
                    raise InvariantFailureError(
                        "identityless legacy hint exists but exact facts cannot be proven"
                    )
            legacy_id = next(
                (
                    row_id
                    for row_id in matching_legacy_ids
                    if row_id not in claimed_legacy_ids
                ),
                None,
            )
            if legacy_id is None:
                return decision
            claimed_legacy_ids.add(legacy_id)
            return VersionDecision(
                kind=VersionDecisionKind.NO_OP,
                version=None,
                previous_version_id=None,
                version_reason=None,
                source_id=None,
            )

        if reconciliation.kind is not LegacyReconciliationKind.LOGICAL_TRANSITION:
            raise InvariantFailureError("unknown legacy reconciliation result")
        if reconciliation.source_facts is None or reconciliation.source_fact_extractor is None:
            raise InvariantFailureError("legacy logical source facts are not fully provable")
        if reconciliation.record_facts is None:
            raise InvariantFailureError("legacy logical record facts are not fully provable")
        legacy = DBPersister._legacy_row_values(rows[0])
        DBPersister._assert_legacy_row_shape(candidate, legacy, reconciliation)
        if candidate.candidate.identity.mode is not IdentityMode.LOGICAL:
            raise InvariantFailureError(
                "legacy logical bridge requires a demonstrated logical identity"
            )
        if legacy["id"] in claimed_legacy_ids or DBPersister._legacy_predecessor_used(
            postgres_cursor, legacy["id"]
        ):
            raise InvariantFailureError("legacy predecessor cannot be reused")

        source_same = DBPersister._typed_values_equal(
            reconciliation.source_fact_extractor(legacy), reconciliation.source_facts
        )
        record_same = DBPersister._legacy_facts_match(
            legacy, reconciliation.record_facts
        )
        if source_same and record_same:
            return VersionDecision(
                kind=VersionDecisionKind.NO_OP,
                version=None,
                previous_version_id=None,
                version_reason=None,
                source_id=None,
            )
        if not source_same:
            if legacy["parser_version"] != candidate.candidate.parser_version:
                raise InvariantFailureError(
                    "legacy source and parser changes cannot be classified uniquely"
                )
            kind = VersionDecisionKind.SOURCE_CHANGE
            reason = "SOURCE_CHANGE"
        elif legacy["parser_version"] != candidate.candidate.parser_version:
            kind = VersionDecisionKind.PARSER_UPGRADE
            reason = "PARSER_UPGRADE"
        else:
            raise InvariantFailureError(
                "legacy source facts are unchanged while record facts diverge"
            )

        version = legacy["version"] + 1
        source_id = v4_source_id(
            source=candidate.candidate.source,
            source_item_id=candidate.source_item_id,
            source_occurrence_key=candidate.source_occurrence_key,
            version=version,
            source_state_hash=candidate.source_state_sha256,
            record_state_hash=candidate.record_state_sha256,
        )
        claimed_legacy_ids.add(legacy["id"])
        return VersionDecision(
            kind=kind,
            version=version,
            previous_version_id=legacy["id"],
            version_reason=VersionReason(reason),
            source_id=source_id,
        )

    @staticmethod
    def _legacy_predecessor_used(postgres_cursor, legacy_id: str) -> bool:
        postgres_cursor.execute(
            "SELECT id FROM core_records WHERE previous_version_id = %s",
            (legacy_id,),
        )
        return postgres_cursor.fetchone() is not None

    @staticmethod
    def _select_legacy_source_id(postgres_cursor, source_id: str):
        postgres_cursor.execute(
            """
            SELECT
                id, source, source_id, system_status, type, timestamp, content,
                entities, events, relations, confidence, version,
                source_item_id, source_occurrence_key, source_state_sha256,
                record_state_sha256, previous_version_id, version_reason,
                provenance ->> 'parser_version'
            FROM core_records
            WHERE source_id = %s
            """,
            (source_id,),
        )
        return postgres_cursor.fetchone()

    @staticmethod
    def _select_legacy_source_rows(postgres_cursor, source: str) -> list[Any]:
        postgres_cursor.execute(
            """
            SELECT
                id, source, source_id, system_status, type, timestamp, content,
                entities, events, relations, confidence, version,
                source_item_id, source_occurrence_key, source_state_sha256,
                record_state_sha256, previous_version_id, version_reason,
                provenance ->> 'parser_version'
            FROM core_records
            WHERE source = %s
              AND source_item_id IS NULL
              AND source_state_sha256 IS NULL
              AND record_state_sha256 IS NULL
            """,
            (source,),
        )
        return list(postgres_cursor.fetchall())

    @staticmethod
    def _legacy_row_values(row) -> dict[str, Any]:
        return DBPersister._row_values(
            row,
            (
                "id", "source", "source_id", "system_status", "type", "timestamp",
                "content", "entities", "events", "relations", "confidence", "version",
                "source_item_id", "source_occurrence_key", "source_state_sha256",
                "record_state_sha256", "previous_version_id", "version_reason",
                "parser_version",
            ),
        )

    @staticmethod
    def _assert_legacy_row_shape(
        candidate: MaterializedCandidate,
        legacy: Mapping[str, Any],
        reconciliation: LegacyReconciliation,
    ) -> None:
        if legacy["source"] != candidate.candidate.source:
            raise InvariantFailureError("legacy reconciliation source is incompatible")
        if (
            not reconciliation.scan_legacy_source
            and legacy["source_id"] != reconciliation.legacy_source_id
        ):
            raise InvariantFailureError("legacy reconciliation source_id is incompatible")
        if any(
            legacy[field] is not None
            for field in (
                "source_item_id", "source_occurrence_key", "source_state_sha256",
                "record_state_sha256", "previous_version_id", "version_reason",
            )
        ) or legacy["version"] != 1:
            raise InvariantFailureError("legacy reconciliation row is not an untouched legacy row")
        if not isinstance(legacy["id"], str) or not legacy["id"]:
            raise InvariantFailureError("legacy reconciliation row has no usable id")

    @staticmethod
    def _legacy_facts_match(
        legacy: Mapping[str, Any], expected: Mapping[str, Any] | None,
    ) -> bool:
        if not expected:
            return False
        return DBPersister._typed_values_equal(
            {field: legacy.get(field) for field in expected}, expected
        )

    @staticmethod
    def _assert_legacy_facts(
        legacy: Mapping[str, Any],
        expected: Mapping[str, Any] | None,
        label: str,
    ) -> None:
        if not DBPersister._legacy_facts_match(legacy, expected):
            raise InvariantFailureError(f"{label} cannot be proven exactly")

    @staticmethod
    def _typed_values_equal(actual: Any, expected: Any) -> bool:
        """Compare a cursor value against JSON-domain evidence without coercion."""

        if isinstance(actual, datetime):
            expected_datetime = DBPersister._expected_datetime(expected)
            if (actual.tzinfo is None) != (expected_datetime.tzinfo is None):
                raise InvariantFailureError("legacy datetime timezone evidence is ambiguous")
            if actual.tzinfo is None:
                return actual == expected_datetime
            return actual.astimezone(timezone.utc) == expected_datetime.astimezone(timezone.utc)
        if isinstance(actual, Decimal):
            try:
                if isinstance(expected, bool) or not isinstance(
                    expected, (Decimal, int, float)
                ):
                    raise TypeError
                if isinstance(expected, float) and not isfinite(expected):
                    raise TypeError
                return actual == Decimal(str(expected))
            except (InvalidOperation, TypeError, ValueError) as error:
                raise InvariantFailureError(
                    "legacy decimal evidence is not exactly comparable"
                ) from error
        if isinstance(actual, Mapping):
            if not isinstance(expected, Mapping) or set(actual) != set(expected):
                if not isinstance(expected, Mapping):
                    raise InvariantFailureError("legacy mapping evidence is incompatible")
                return False
            return all(
                DBPersister._typed_values_equal(actual[key], expected[key])
                for key in sorted(actual)
            )
        if isinstance(actual, Sequence) and not isinstance(actual, (str, bytes, bytearray)):
            if not isinstance(expected, Sequence) or isinstance(
                expected, (str, bytes, bytearray)
            ):
                raise InvariantFailureError("legacy sequence evidence is incompatible")
            if len(actual) != len(expected):
                return False
            return all(
                DBPersister._typed_values_equal(left, right)
                for left, right in zip(actual, expected, strict=True)
            )
        if actual is None:
            return expected is None
        if isinstance(actual, bool):
            if not isinstance(expected, bool):
                raise InvariantFailureError("legacy boolean evidence is incompatible")
            return actual == expected
        if isinstance(actual, int):
            if isinstance(expected, bool) or not isinstance(expected, int):
                raise InvariantFailureError("legacy integer evidence is incompatible")
            return actual == expected
        if isinstance(actual, str):
            if not isinstance(expected, str):
                raise InvariantFailureError("legacy text evidence is incompatible")
            return actual == expected
        raise InvariantFailureError(
            f"legacy value type {type(actual).__name__} is not safely comparable"
        )

    @staticmethod
    def _expected_datetime(expected: Any) -> datetime:
        if isinstance(expected, datetime):
            return expected
        if not isinstance(expected, str):
            raise InvariantFailureError("legacy datetime evidence is incompatible")
        try:
            return datetime.fromisoformat(expected.replace("Z", "+00:00"))
        except ValueError as error:
            raise InvariantFailureError("legacy datetime evidence is invalid") from error

    @staticmethod
    def _ensure_source_id_absent(
        postgres_cursor,
        candidate: MaterializedCandidate,
        decision: VersionDecision,
    ) -> bool:
        row = DBPersister._select_source_id(postgres_cursor, decision.source_id)
        if row is None:
            return False
        DBPersister._assert_compatible_row(candidate, decision, row)
        return True

    @staticmethod
    def _verify_source_id_conflict(
        postgres_cursor,
        candidate: MaterializedCandidate,
        decision: VersionDecision,
    ) -> None:
        row = DBPersister._select_source_id(postgres_cursor, decision.source_id)
        if row is None:
            raise InvariantFailureError(
                "source_id conflict was reported without a persisted row"
            )
        DBPersister._assert_compatible_row(candidate, decision, row)

    @staticmethod
    def _select_source_id(postgres_cursor, source_id: str | None):
        postgres_cursor.execute(
            """
            SELECT
                source, source_item_id, source_occurrence_key,
                source_state_sha256, record_state_sha256, version,
                previous_version_id, version_reason,
                provenance ->> 'parser_version'
            FROM core_records
            WHERE source_id = %s
            """,
            (source_id,),
        )
        return postgres_cursor.fetchone()

    @staticmethod
    def _assert_compatible_row(
        candidate: MaterializedCandidate,
        decision: VersionDecision,
        row,
    ) -> None:
        actual = DBPersister._row_values(
            row,
            (
                "source",
                "source_item_id",
                "source_occurrence_key",
                "source_state_sha256",
                "record_state_sha256",
                "version",
                "previous_version_id",
                "version_reason",
                "parser_version",
            ),
        )
        expected = {
            "source": candidate.candidate.source,
            "source_item_id": candidate.source_item_id,
            "source_occurrence_key": candidate.source_occurrence_key,
            "source_state_sha256": candidate.source_state_sha256,
            "record_state_sha256": candidate.record_state_sha256,
            "version": decision.version,
            "previous_version_id": decision.previous_version_id,
            "version_reason": (
                decision.version_reason.value
                if decision.version_reason is not None
                else None
            ),
        }
        actual.pop("parser_version")
        if actual != expected:
            raise InvariantFailureError(
                "same source_id has incompatible VERSION-01 metadata or fingerprints"
            )

    @staticmethod
    def _materialize_v4_record(
        request: V4PersistRequest,
        candidate: MaterializedCandidate,
        decision: VersionDecision,
    ) -> CoreRecord:
        payload = dict(request.record_data)
        payload.update(
            id="v4-validation-only",
            source=candidate.candidate.source,
            source_id=decision.source_id,
            source_item_id=candidate.source_item_id,
            source_occurrence_key=candidate.source_occurrence_key,
            source_state_sha256=candidate.source_state_sha256,
            record_state_sha256=candidate.record_state_sha256,
            previous_version_id=decision.previous_version_id,
            version_reason=(
                decision.version_reason.value
                if decision.version_reason is not None
                else None
            ),
            version=decision.version,
        )
        validated = CoreRecord.model_validate(payload)
        return validated.model_copy(update={"id": str(uuid.uuid4())})

    @staticmethod
    def _validate_v4_record_state(
        request: V4PersistRequest,
        candidate: MaterializedCandidate,
    ) -> None:
        record_state = candidate.candidate.record_state
        if not isinstance(record_state, Mapping):
            raise ValueError("V4 SourceCandidate.record_state must be an object")
        if not isinstance(request.record_data, Mapping):
            raise ValueError("V4 record_data must be an object")

        managed_fields = {
            "id",
            "source",
            "source_id",
            "source_item_id",
            "source_occurrence_key",
            "source_state_sha256",
            "record_state_sha256",
            "previous_version_id",
            "version_reason",
            "version",
        }
        supplied_managed = managed_fields.intersection(request.record_data)
        if supplied_managed:
            names = ", ".join(sorted(supplied_managed))
            raise ValueError(
                f"record_data contains DBPersister-managed fields: {names}"
            )

        provenance = request.record_data.get("provenance")
        if isinstance(provenance, Mapping):
            parser_version = provenance.get("parser_version")
        else:
            parser_version = getattr(provenance, "parser_version", None)
        if parser_version != candidate.candidate.parser_version:
            raise ValueError(
                "record_data provenance.parser_version must match SourceCandidate"
            )

        try:
            observed_record_state = DBPersister._persistible_record_state(
                request.record_data
            )
            observed_candidate = SourceCandidate(
                source=candidate.candidate.source,
                parser_version=candidate.candidate.parser_version,
                source_state=candidate.candidate.source_state,
                record_state=observed_record_state,
                identity=candidate.candidate.identity,
            )
        except (KeyError, TypeError, ValueError) as error:
            raise InvariantFailureError(
                "record_data cannot produce the declared canonical record_state"
            ) from error
        if record_state_sha256(observed_candidate) != candidate.record_state_sha256:
            raise InvariantFailureError(
                "record_data diverges from the declared canonical record_state"
            )

    @staticmethod
    def _persistible_record_state(payload: Mapping[str, Any]) -> dict[str, Any]:
        """Derive the V4 record projection from the CoreRecord payload itself."""

        return {
            field: DBPersister._remove_nonpersistible_fields(payload[field])
            for field in DBPersister._PERSISTIBLE_RECORD_FIELDS
            if field in payload
        }

    @staticmethod
    def _remove_nonpersistible_fields(value: Any) -> Any:
        if isinstance(value, Mapping):
            return {
                key: DBPersister._remove_nonpersistible_fields(item)
                for key, item in value.items()
                if key not in _FORBIDDEN_RECORD_STATE_KEYS
            }
        if isinstance(value, list):
            return [DBPersister._remove_nonpersistible_fields(item) for item in value]
        return value

    @staticmethod
    def _row_values(row, columns: tuple[str, ...]) -> dict[str, Any]:
        if isinstance(row, Mapping):
            return {column: row[column] for column in columns}
        return dict(zip(columns, row, strict=True))

    @staticmethod
    def _insert_v4_record(postgres_cursor, rec: CoreRecord) -> None:
        postgres_cursor.execute(
            """
            INSERT INTO core_records (
                id, schema_version, previous_version_id, system_status,
                type, source, source_id, timestamp, content, entities,
                events, relations, provenance, confidence, version,
                source_item_id, source_occurrence_key, source_state_sha256,
                record_state_sha256, version_reason
            ) VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
            )
            ON CONFLICT (source_id) DO NOTHING
            """,
            (
                rec.id,
                rec.schema_version,
                rec.previous_version_id,
                rec.system_status,
                rec.type,
                rec.source,
                rec.source_id,
                rec.timestamp,
                json.dumps(rec.content.model_dump(mode="json")),
                json.dumps([e.model_dump(mode="json") for e in rec.entities]),
                json.dumps([e.model_dump(mode="json") for e in rec.events]),
                json.dumps([r.model_dump(mode="json") for r in rec.relations]),
                json.dumps(rec.provenance.model_dump(mode="json")),
                rec.confidence,
                rec.version,
                rec.source_item_id,
                rec.source_occurrence_key,
                rec.source_state_sha256,
                rec.record_state_sha256,
                rec.version_reason,
            ),
        )

    @staticmethod
    def _project_v4_records(neo4j_session, records: List[CoreRecord]) -> None:
        for rec in records:
            neo4j_session.run(
                """
                MERGE (cr:CoreRecord {id: $id})
                ON CREATE SET cr.type = $type, cr.source = $source,
                              cr.timestamp = $timestamp, cr.confidence = $confidence
                """,
                id=rec.id,
                type=rec.type,
                source=rec.source,
                timestamp=rec.timestamp.isoformat(),
                confidence=rec.confidence,
            )

            for ent in rec.entities:
                neo4j_session.run(
                    """
                    MERGE (e:Entity {id: $id})
                    ON CREATE SET e.type = $type, e.name = $name,
                                  e.attributes = $attributes,
                                  e.confidence = $confidence
                    """,
                    id=ent.entity_id,
                    type=ent.type,
                    name=ent.name,
                    attributes=json.dumps(ent.attributes),
                    confidence=ent.confidence,
                )
                neo4j_session.run(
                    """
                    MATCH (cr:CoreRecord {id: $record_id})
                    MATCH (e:Entity {id: $entity_id})
                    MERGE (e)-[:MENTIONED_IN]->(cr)
                    """,
                    record_id=rec.id,
                    entity_id=ent.entity_id,
                )

            for evt in rec.events:
                neo4j_session.run(
                    """
                    MERGE (ev:Event {id: $id})
                    ON CREATE SET ev.type = $type, ev.start_time = $start_time,
                                  ev.description = $description, ev.confidence = $confidence
                    """,
                    id=evt.event_id,
                    type=evt.type,
                    start_time=evt.start_time.isoformat(),
                    description=evt.description,
                    confidence=evt.confidence,
                )
                neo4j_session.run(
                    """
                    MATCH (ev:Event {id: $event_id})
                    MATCH (cr:CoreRecord {id: $record_id})
                    MERGE (ev)-[:PART_OF]->(cr)
                    """,
                    event_id=evt.event_id,
                    record_id=rec.id,
                )
