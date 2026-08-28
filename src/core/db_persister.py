import json
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, List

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
    classify_identityless,
    classify_logical,
    materialize_snapshot,
    record_state_sha256,
)


@dataclass(frozen=True)
class V4PersistRequest:
    """Candidate facts plus the payload to validate and materialize."""

    candidate: SourceCandidate
    record_data: Mapping[str, Any]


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

        try:
            materialized = materialize_snapshot(
                [request.candidate for request in requests]
            )
            for request, candidate in zip(requests, materialized, strict=True):
                self._validate_v4_record_state(request, candidate)
                decision = self._classify_v4(postgres_cursor, candidate)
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
