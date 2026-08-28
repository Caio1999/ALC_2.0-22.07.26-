import json
import uuid
from datetime import datetime, timezone

import pytest

from src.core.db_persister import DBPersister, V4PersistRequest
from src.core.schema_models import Content, CoreRecord, Entity, Event, Provenance
from src.core.versioning import (
    IdentityMode,
    IdentityPolicy,
    InvariantFailureError,
    SourceCandidate,
    classify_identityless,
    classify_logical,
    materialize_snapshot,
)


class FakePostgresCursor:
    def __init__(self, connection):
        self.connection = connection
        self.rowcount = -1
        self.rowcount_history = []
        self.execute_calls = []
        self.closed = False

    def execute(self, query, params):
        normalized_query = " ".join(query.split()).upper()
        self.execute_calls.append((query, params))

        if normalized_query.startswith("SELECT"):
            self.connection.select_attempted = True
            raise AssertionError(
                "DBPersister não deve consultar existing_source_ids após os INSERTs"
            )

        if not normalized_query.startswith("INSERT INTO CORE_RECORDS"):
            raise AssertionError(f"SQL inesperado no fake PostgreSQL: {normalized_query}")

        self.connection.insert_attempts += 1
        if self.connection.fail_on_attempt == self.connection.insert_attempts:
            raise RuntimeError("falha PostgreSQL sintética")

        source_id = params[6]
        known_source_ids = (
            self.connection.committed_source_ids
            | self.connection.pending_source_ids
        )

        if source_id in known_source_ids:
            self.rowcount = 0
        else:
            self.connection.pending_source_ids.add(source_id)
            self.rowcount = 1

        self.rowcount_history.append(self.rowcount)

    def close(self):
        self.closed = True


class FakePostgresConnection:
    def __init__(self, existing_source_ids=None, fail_on_attempt=None):
        self.committed_source_ids = set(existing_source_ids or [])
        self.pending_source_ids = set()
        self.fail_on_attempt = fail_on_attempt
        self.insert_attempts = 0
        self.select_attempted = False
        self.commit_calls = 0
        self.rollback_calls = 0
        self.cursors = []

    def cursor(self):
        cursor = FakePostgresCursor(self)
        self.cursors.append(cursor)
        return cursor

    def commit(self):
        self.commit_calls += 1
        self.committed_source_ids.update(self.pending_source_ids)
        self.pending_source_ids.clear()

    def rollback(self):
        self.rollback_calls += 1
        self.pending_source_ids.clear()


class FakeNeo4jSession:
    def __init__(self, driver):
        self.driver = driver
        self.closed = False

    def run(self, query, **params):
        self.driver.run_calls.append((query, params))

    def close(self):
        self.closed = True


class FakeNeo4jDriver:
    def __init__(self):
        self.run_calls = []
        self.sessions = []

    def session(self):
        session = FakeNeo4jSession(self)
        self.sessions.append(session)
        return session


class FakeDBConnection:
    def __init__(self, postgres=None, neo4j=None):
        self.postgres = postgres or FakePostgresConnection()
        self.neo4j = neo4j or FakeNeo4jDriver()

    def connect_postgres(self):
        return self.postgres

    def connect_neo4j(self):
        return self.neo4j


FIXED_TIMESTAMP = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)


def make_record(record_id, source_id, with_graph_data=False):
    entities = []
    events = []

    if with_graph_data:
        entities = [
            Entity(
                entity_id=f"entity-{record_id}",
                type="CONCEPT",
                name=f"Entity {record_id}",
                confidence=1.0,
            )
        ]
        events = [
            Event(
                event_id=f"event-{record_id}",
                type="SYNTHETIC_EVENT",
                start_time=FIXED_TIMESTAMP,
                description="Synthetic event",
                confidence=1.0,
            )
        ]

    return CoreRecord(
        id=record_id,
        type="observation",
        source="synthetic",
        source_id=source_id,
        timestamp=FIXED_TIMESTAMP,
        content=Content(raw_text="synthetic", normalized_text="synthetic"),
        entities=entities,
        events=events,
        provenance=Provenance(
            origin_system="synthetic",
            ingestion_method="unit_test",
            ingestion_timestamp=FIXED_TIMESTAMP,
            parser_version="test",
        ),
        confidence=1.0,
    )


def projected_record_ids(neo4j):
    return [
        params["id"]
        for query, params in neo4j.run_calls
        if "MERGE (cr:CoreRecord" in query
    ]


def test_persist_projects_every_record_from_an_entirely_new_batch():
    db = FakeDBConnection()
    persister = DBPersister(db)
    records = [
        make_record("record-1", "source-1"),
        make_record("record-2", "source-2"),
    ]

    assert persister.persist(records) is True

    assert db.postgres.committed_source_ids == {"source-1", "source-2"}
    assert projected_record_ids(db.neo4j) == ["record-1", "record-2"]
    assert db.postgres.commit_calls == 1
    assert db.postgres.rollback_calls == 0
    assert db.postgres.select_attempted is False


def test_second_literally_identical_ingestion_adds_nothing_to_either_database():
    db = FakeDBConnection()
    persister = DBPersister(db)
    record = make_record("record-1", "source-1")

    assert persister.persist([record]) is True
    postgres_count_after_first_ingestion = len(db.postgres.committed_source_ids)
    neo4j_count_after_first_ingestion = len(db.neo4j.run_calls)

    assert persister.persist([record]) is True

    assert len(db.postgres.committed_source_ids) == postgres_count_after_first_ingestion
    assert len(db.neo4j.run_calls) == neo4j_count_after_first_ingestion
    assert projected_record_ids(db.neo4j) == ["record-1"]
    assert db.postgres.select_attempted is False


def test_same_source_id_with_a_different_record_id_is_not_projected_again():
    db = FakeDBConnection()
    persister = DBPersister(db)
    first = make_record("record-original", "shared-source")
    conflicting = make_record("record-conflicting", "shared-source")

    assert persister.persist([first]) is True
    postgres_count_after_first_ingestion = len(db.postgres.committed_source_ids)
    neo4j_count_after_first_ingestion = len(db.neo4j.run_calls)

    assert persister.persist([conflicting]) is True

    assert len(db.postgres.committed_source_ids) == postgres_count_after_first_ingestion
    assert len(db.neo4j.run_calls) == neo4j_count_after_first_ingestion
    assert projected_record_ids(db.neo4j) == ["record-original"]
    assert "record-conflicting" not in projected_record_ids(db.neo4j)
    assert db.postgres.select_attempted is False


def test_mixed_batch_projects_only_the_new_record():
    postgres = FakePostgresConnection(existing_source_ids={"duplicate-source"})
    db = FakeDBConnection(postgres=postgres)
    persister = DBPersister(db)
    duplicate = make_record("record-duplicate", "duplicate-source")
    new = make_record("record-new", "new-source")

    assert persister.persist([duplicate, new]) is True

    assert db.postgres.committed_source_ids == {
        "duplicate-source",
        "new-source",
    }
    assert projected_record_ids(db.neo4j) == ["record-new"]
    assert db.postgres.select_attempted is False


def test_entirely_duplicate_batch_does_not_project_any_record():
    postgres = FakePostgresConnection(
        existing_source_ids={"duplicate-1", "duplicate-2"}
    )
    db = FakeDBConnection(postgres=postgres)
    persister = DBPersister(db)
    records = [
        make_record("record-1", "duplicate-1"),
        make_record("record-2", "duplicate-2"),
    ]

    assert persister.persist(records) is True

    assert projected_record_ids(db.neo4j) == []
    assert db.neo4j.run_calls == []
    assert db.postgres.commit_calls == 1
    assert db.postgres.rollback_calls == 0
    assert db.postgres.select_attempted is False


def test_conflict_inside_batch_projects_only_the_first_record():
    db = FakeDBConnection()
    persister = DBPersister(db)
    first = make_record("record-first", "shared-source")
    second = make_record("record-second", "shared-source")

    assert persister.persist([first, second]) is True

    assert db.postgres.committed_source_ids == {"shared-source"}
    assert db.postgres.cursors[0].rowcount_history == [1, 0]
    assert projected_record_ids(db.neo4j) == ["record-first"]
    assert "record-second" not in projected_record_ids(db.neo4j)
    assert db.postgres.select_attempted is False


def test_postgres_failure_rolls_back_without_any_neo4j_projection():
    postgres = FakePostgresConnection(fail_on_attempt=2)
    db = FakeDBConnection(postgres=postgres)
    persister = DBPersister(db)
    records = [
        make_record("record-1", "source-1"),
        make_record("record-2", "source-2"),
    ]

    assert persister.persist(records) is False

    assert db.postgres.committed_source_ids == set()
    assert db.postgres.pending_source_ids == set()
    assert db.postgres.commit_calls == 0
    assert db.postgres.rollback_calls == 1
    assert db.neo4j.run_calls == []
    assert db.postgres.select_attempted is False


def test_new_record_preserves_all_legitimate_neo4j_projection_calls():
    db = FakeDBConnection()
    persister = DBPersister(db)
    record = make_record("record-graph", "source-graph", with_graph_data=True)

    assert persister.persist([record]) is True

    assert projected_record_ids(db.neo4j) == ["record-graph"]
    assert len(db.neo4j.run_calls) == 5

    queries = [query for query, _ in db.neo4j.run_calls]
    assert any("MERGE (e:Entity" in query for query in queries)
    assert any("MERGE (e)-[:MENTIONED_IN]->(cr)" in query for query in queries)
    assert any("MERGE (ev:Event" in query for query in queries)
    assert any("MERGE (ev)-[:PART_OF]->(cr)" in query for query in queries)

    all_params = [params for _, params in db.neo4j.run_calls]
    assert any(params.get("record_id") == "record-graph" for params in all_params)
    assert db.postgres.commit_calls == 1
    assert db.postgres.rollback_calls == 0
    assert db.postgres.select_attempted is False


class V4FakePostgresCursor:
    def __init__(self, connection):
        self.connection = connection
        self.rowcount = -1
        self.fetchone_result = None
        self.execute_calls = []
        self.closed = False

    def execute(self, query, params):
        normalized_query = " ".join(query.split()).upper()
        self.execute_calls.append((query, params))
        records = self.connection.committed_records + self.connection.pending_records

        if normalized_query.startswith("SELECT"):
            if "WHERE SOURCE = %S AND SOURCE_ITEM_ID = %S" in normalized_query:
                source, source_item_id = params
                matches = [
                    record
                    for record in records
                    if record["source"] == source
                    and record["source_item_id"] == source_item_id
                ]
                self.fetchone_result = (
                    max(matches, key=lambda record: record["version"])
                    if matches
                    else None
                )
            elif "WHERE SOURCE_ID = %S" in normalized_query:
                if self.connection.on_source_id_lookup is not None:
                    self.connection.committed_records.append(
                        self.connection.on_source_id_lookup
                    )
                    self.connection.on_source_id_lookup = None
                    records = (
                        self.connection.committed_records
                        + self.connection.pending_records
                    )
                source_id = params[0]
                self.fetchone_result = next(
                    (record for record in records if record["source_id"] == source_id),
                    None,
                )
            else:
                raise AssertionError(f"SELECT V4 inesperado: {normalized_query}")
            self.rowcount = -1
            return

        if not normalized_query.startswith("INSERT INTO CORE_RECORDS"):
            raise AssertionError(f"SQL V4 inesperado: {normalized_query}")

        self.connection.insert_attempts += 1
        source_id = params[6]
        if self.connection.on_insert is not None:
            self.connection.committed_records.append(self.connection.on_insert)
            self.connection.on_insert = None
            records = self.connection.committed_records + self.connection.pending_records
        if any(record["source_id"] == source_id for record in records):
            self.rowcount = 0
            return

        provenance = json.loads(params[12])
        self.connection.pending_records.append(
            {
                "id": params[0],
                "previous_version_id": params[2],
                "source": params[5],
                "source_id": source_id,
                "version": params[14],
                "source_item_id": params[15],
                "source_occurrence_key": params[16],
                "source_state_sha256": params[17],
                "record_state_sha256": params[18],
                "version_reason": params[19],
                "parser_version": provenance["parser_version"],
                "content": json.loads(params[8]),
            }
        )
        self.rowcount = 1

    def fetchone(self):
        return self.fetchone_result

    def close(self):
        self.closed = True


class V4FakePostgresConnection:
    def __init__(self, existing_records=None):
        self.committed_records = list(existing_records or [])
        self.pending_records = []
        self.commit_calls = 0
        self.rollback_calls = 0
        self.insert_attempts = 0
        self.on_source_id_lookup = None
        self.on_insert = None
        self.cursors = []

    def cursor(self):
        cursor = V4FakePostgresCursor(self)
        self.cursors.append(cursor)
        return cursor

    def commit(self):
        self.commit_calls += 1
        self.committed_records.extend(self.pending_records)
        self.pending_records.clear()

    def rollback(self):
        self.rollback_calls += 1
        self.pending_records.clear()


def make_v4_request(
    *,
    source_state="A",
    record_state="record-A",
    parser_version="parser-1",
    identityless=False,
    candidate_record_state=None,
):
    identity = (
        IdentityPolicy(mode=IdentityMode.MULTISET)
        if identityless
        else IdentityPolicy(mode=IdentityMode.LOGICAL, source_item_id="item-1")
    )
    record_state_payload = {
        "type": "observation",
        "timestamp": FIXED_TIMESTAMP.isoformat(),
        "content": {
            "raw_text": f"synthetic {record_state}",
            "normalized_text": f"synthetic {record_state}",
        },
        "provenance": {
            "origin_system": "synthetic",
            "ingestion_method": "unit_test",
        },
        "confidence": 1,
    }
    candidate = SourceCandidate(
        source="synthetic",
        parser_version=parser_version,
        source_state={"state": source_state},
        record_state=(
            record_state_payload
            if candidate_record_state is None
            else candidate_record_state
        ),
        identity=identity,
    )
    return V4PersistRequest(
        candidate=candidate,
        record_data={
            "type": "observation",
            "timestamp": FIXED_TIMESTAMP.isoformat(),
            "content": {
                "raw_text": f"synthetic {record_state}",
                "normalized_text": f"synthetic {record_state}",
            },
            "provenance": {
                "origin_system": "synthetic",
                "ingestion_method": "unit_test",
                "ingestion_timestamp": FIXED_TIMESTAMP.isoformat(),
                "parser_version": parser_version,
            },
            "confidence": 1,
        },
    )


def make_v4_db(existing_records=None):
    postgres = V4FakePostgresConnection(existing_records)
    return FakeDBConnection(postgres=postgres)


def persisted_v4_metadata(request, *, record_id="persisted-v1", parser_version=None):
    materialized = materialize_snapshot([request.candidate])[0]
    if request.candidate.identity.mode is IdentityMode.LOGICAL:
        decision = classify_logical(materialized, None)
    else:
        decision = classify_identityless(materialized, None)
    return {
        "id": record_id,
        "source": request.candidate.source,
        "source_id": decision.source_id,
        "source_item_id": materialized.source_item_id,
        "source_occurrence_key": materialized.source_occurrence_key,
        "source_state_sha256": materialized.source_state_sha256,
        "record_state_sha256": materialized.record_state_sha256,
        "version": decision.version,
        "previous_version_id": decision.previous_version_id,
        "version_reason": (
            decision.version_reason.value if decision.version_reason else None
        ),
        "parser_version": parser_version or request.candidate.parser_version,
    }


def test_v4_rejects_divergent_legacy_record_data_before_persistence(monkeypatch):
    request = make_v4_request(record_state="A")
    db = make_v4_db()

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for divergent record data")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    divergent = V4PersistRequest(
        candidate=request.candidate,
        record_data={
            "type": "observation",
            "timestamp": FIXED_TIMESTAMP.isoformat(),
            "content": {"raw_text": "B", "normalized_text": "B"},
            "provenance": request.record_data["provenance"],
            "confidence": 1,
        },
    )
    with pytest.raises(InvariantFailureError, match="diverges"):
        DBPersister(db).persist_v4([divergent])

    assert db.postgres.insert_attempts == 0
    assert db.neo4j.run_calls == []


def test_v4_divergent_payload_cannot_be_reclassified_as_no_op(monkeypatch):
    db = make_v4_db()
    generated_ids = []

    def generate_uuid():
        value = uuid.UUID(f"00000000-0000-4000-8000-{len(generated_ids) + 1:012d}")
        generated_ids.append(value)
        return value

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", generate_uuid)
    persister = DBPersister(db)
    baseline = make_v4_request(record_state="A")
    assert persister.persist_v4([baseline]) is True

    divergent = V4PersistRequest(
        candidate=baseline.candidate,
        record_data={
            **baseline.record_data,
            "content": {"raw_text": "B", "normalized_text": "B"},
        },
    )
    with pytest.raises(InvariantFailureError, match="diverges"):
        persister.persist_v4([divergent])

    assert len(generated_ids) == 1
    assert db.postgres.insert_attempts == 1
    assert len(projected_record_ids(db.neo4j)) == 1


def test_v4_uses_the_canonical_record_state_for_fingerprint_and_payload():
    request = make_v4_request(record_state="coherent")
    materialized = materialize_snapshot([request.candidate])[0]
    db = make_v4_db()

    assert DBPersister(db).persist_v4([request]) is True

    inserted = db.postgres.committed_records[0]
    assert inserted["record_state_sha256"] == materialized.record_state_sha256
    assert inserted["content"] == request.candidate.record_state["content"]


@pytest.mark.parametrize(
    "candidate_record_state",
    [
        {},
        {
            "type": "observation",
            "timestamp": FIXED_TIMESTAMP.isoformat(),
            "provenance": {
                "origin_system": "synthetic",
                "ingestion_method": "unit_test",
            },
            "confidence": 1,
        },
    ],
    ids=["empty", "partial_without_content"],
)
def test_v4_rejects_empty_or_partial_candidate_record_state_before_persistence(
    candidate_record_state, monkeypatch
):
    db = make_v4_db()
    request = make_v4_request(candidate_record_state=candidate_record_state)

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for incomplete record_state")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    with pytest.raises(InvariantFailureError, match="diverges"):
        DBPersister(db).persist_v4([request])

    assert db.postgres.insert_attempts == 0
    assert db.neo4j.run_calls == []


def test_v4_identityless_same_fingerprints_new_parser_is_no_op(monkeypatch):
    db = make_v4_db()
    generated_ids = []

    def generate_uuid():
        value = uuid.UUID(f"00000000-0000-4000-8000-{len(generated_ids) + 1:012d}")
        generated_ids.append(value)
        return value

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", generate_uuid)
    persister = DBPersister(db)

    assert persister.persist_v4([make_v4_request(identityless=True)]) is True
    assert persister.persist_v4(
        [make_v4_request(identityless=True, parser_version="parser-2")]
    ) is True

    inserted = db.postgres.committed_records
    assert len(inserted) == 1
    assert inserted[0]["previous_version_id"] is None
    assert inserted[0]["version_reason"] is None
    assert len(generated_ids) == 1
    assert db.postgres.insert_attempts == 1
    assert len(projected_record_ids(db.neo4j)) == 1


def test_v4_compatible_concurrent_duplicate_converges_before_uuid(monkeypatch):
    request = make_v4_request()
    db = make_v4_db()
    db.postgres.on_source_id_lookup = persisted_v4_metadata(
        request, parser_version="parser-2"
    )

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for a visible duplicate")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    assert DBPersister(db).persist_v4([request]) is True
    assert len(db.postgres.committed_records) == 1
    assert db.postgres.insert_attempts == 0
    assert db.neo4j.run_calls == []


def test_v4_compatible_insert_conflict_converges_without_projection(monkeypatch):
    request = make_v4_request()
    db = make_v4_db()
    db.postgres.on_insert = persisted_v4_metadata(request, parser_version="parser-2")
    generated_ids = []

    def generate_uuid():
        value = uuid.UUID(f"00000000-0000-4000-8000-{len(generated_ids) + 1:012d}")
        generated_ids.append(value)
        return value

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", generate_uuid)

    assert DBPersister(db).persist_v4([request]) is True
    assert len(db.postgres.committed_records) == 1
    assert db.postgres.insert_attempts == 1
    assert len(generated_ids) == 1
    assert db.neo4j.run_calls == []


def test_v4_incompatible_concurrent_duplicate_stops_before_uuid(monkeypatch):
    request = make_v4_request()
    incompatible = persisted_v4_metadata(request)
    incompatible["record_state_sha256"] = "f" * 64
    db = make_v4_db()
    db.postgres.on_source_id_lookup = incompatible

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for an incompatible duplicate")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    with pytest.raises(InvariantFailureError, match="incompatible"):
        DBPersister(db).persist_v4([request])

    assert db.postgres.insert_attempts == 0
    assert db.neo4j.run_calls == []


def test_v4_logical_persistence_selects_b_as_head_for_a_b_a():
    db = make_v4_db()
    persister = DBPersister(db)

    assert persister.persist_v4([make_v4_request(source_state="A", record_state="A")])
    assert persister.persist_v4([make_v4_request(source_state="B", record_state="B")])
    assert persister.persist_v4([make_v4_request(source_state="A", record_state="A")])

    first, second, third = db.postgres.committed_records
    assert [record["version"] for record in (first, second, third)] == [1, 2, 3]
    assert third["previous_version_id"] == second["id"]
    assert third["version_reason"] == "SOURCE_CHANGE"


def test_v4_invalid_logical_head_with_null_fingerprint_stops_before_uuid(monkeypatch):
    request = make_v4_request()
    invalid_head = persisted_v4_metadata(request)
    invalid_head["source_state_sha256"] = None
    db = make_v4_db([invalid_head])

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for an invalid V4 head")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    with pytest.raises(InvariantFailureError, match="logical head is invalid"):
        DBPersister(db).persist_v4([request])

    assert db.postgres.insert_attempts == 0
    assert db.neo4j.run_calls == []


def test_v4_logical_new_is_v1_and_exact_repetitions_are_no_op(monkeypatch):
    db = make_v4_db()
    generated_ids = []

    def generate_uuid():
        value = uuid.UUID(f"00000000-0000-4000-8000-{len(generated_ids) + 1:012d}")
        generated_ids.append(value)
        return value

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", generate_uuid)
    persister = DBPersister(db)
    request = make_v4_request()

    assert persister.persist_v4([request]) is True
    assert persister.persist_v4([request]) is True
    same_fingerprints_new_parser = make_v4_request(parser_version="parser-2")
    assert persister.persist_v4([same_fingerprints_new_parser]) is True

    assert len(db.postgres.committed_records) == 1
    inserted = db.postgres.committed_records[0]
    assert inserted["version"] == 1
    assert inserted["previous_version_id"] is None
    assert inserted["version_reason"] is None
    assert len(generated_ids) == 1
    assert projected_record_ids(db.neo4j) == [str(generated_ids[0])]


@pytest.mark.parametrize(
    ("source_state", "record_state", "parser_version", "expected_reason"),
    [
        ("B", "record-B", "parser-1", "SOURCE_CHANGE"),
        ("A", "record-upgraded", "parser-2", "PARSER_UPGRADE"),
        ("B", "record-B", "parser-2", "SOURCE_CHANGE"),
    ],
)
def test_v4_logical_changes_create_linked_versions(
    source_state, record_state, parser_version, expected_reason
):
    db = make_v4_db()
    persister = DBPersister(db)

    assert persister.persist_v4([make_v4_request()]) is True
    assert persister.persist_v4(
        [
            make_v4_request(
                source_state=source_state,
                record_state=record_state,
                parser_version=parser_version,
            )
        ]
    ) is True

    first, second = db.postgres.committed_records
    assert second["version"] == 2
    assert second["previous_version_id"] == first["id"]
    assert second["version_reason"] == expected_reason
    assert len(projected_record_ids(db.neo4j)) == 2


def test_v4_logical_changed_record_same_parser_stops_and_does_not_project():
    db = make_v4_db()
    persister = DBPersister(db)
    assert persister.persist_v4([make_v4_request()]) is True
    projected_before_stop = list(projected_record_ids(db.neo4j))

    with pytest.raises(InvariantFailureError, match="unchanged"):
        persister.persist_v4([make_v4_request(record_state="unexpected")])

    assert len(db.postgres.committed_records) == 1
    assert db.postgres.rollback_calls == 1
    assert projected_record_ids(db.neo4j) == projected_before_stop


def test_v4_identityless_new_is_standalone_and_exact_repeat_is_no_op():
    db = make_v4_db()
    persister = DBPersister(db)
    request = make_v4_request(identityless=True)

    assert persister.persist_v4([request]) is True
    assert persister.persist_v4([request]) is True

    assert len(db.postgres.committed_records) == 1
    inserted = db.postgres.committed_records[0]
    assert inserted["source_item_id"] is None
    assert inserted["source_occurrence_key"] is not None
    assert inserted["version"] == 1
    assert inserted["previous_version_id"] is None
    assert inserted["version_reason"] is None
    assert len(projected_record_ids(db.neo4j)) == 1


def test_v4_same_source_id_with_incompatible_fingerprints_stops_before_uuid(
    monkeypatch,
):
    request = make_v4_request(identityless=True)
    materialized = materialize_snapshot([request.candidate])[0]
    decision = classify_identityless(materialized, None)
    incompatible = {
        "id": "existing-id",
        "source": "synthetic",
        "source_id": decision.source_id,
        "source_item_id": None,
        "source_occurrence_key": materialized.source_occurrence_key,
        "source_state_sha256": "f" * 64,
        "record_state_sha256": materialized.record_state_sha256,
        "version": 1,
        "previous_version_id": None,
        "version_reason": None,
        "parser_version": "parser-1",
    }
    db = make_v4_db([incompatible])

    def forbidden_uuid():
        raise AssertionError("UUID must not be generated for an invariant STOP")

    monkeypatch.setattr("src.core.db_persister.uuid.uuid4", forbidden_uuid)

    with pytest.raises(InvariantFailureError, match="incompatible"):
        DBPersister(db).persist_v4([request])

    assert db.postgres.rollback_calls == 1
    assert db.neo4j.run_calls == []
