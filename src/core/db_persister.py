import json
from typing import List
from src.core.schema_models import CoreRecord
from src.core.db_connection import DBConnection


class DBPersister:
    """Persiste CoreRecords no PostgreSQL e Neo4j com rollback e idempotência."""

    def __init__(self, db: DBConnection):
        self.db = db
        self.postgres = db.connect_postgres()
        self.neo4j = db.connect_neo4j()

    def persist(self, records: List[CoreRecord]) -> bool:
        postgres_cursor = self.postgres.cursor()
        neo4j_session = self.neo4j.session()
        inserted_count = 0
        skipped_count = 0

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
                else:
                    skipped_count += 1

            # 2. Busca source_ids já existentes
            source_ids = [rec.source_id for rec in records]
            placeholders = ",".join(["%s"] * len(source_ids))
            postgres_cursor.execute(
                f"SELECT source_id FROM core_records WHERE source_id IN ({placeholders})",
                source_ids,
            )
            existing_source_ids = {row[0] for row in postgres_cursor.fetchall()}

            # 3. Insere no Neo4j (MERGE)
            for rec in records:
                if rec.source_id not in existing_source_ids:
                    continue  # não foi inserido no Postgres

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
