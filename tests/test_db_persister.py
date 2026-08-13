from datetime import datetime, timezone

from src.core.db_persister import DBPersister
from src.core.schema_models import Content, CoreRecord, Entity, Event, Provenance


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
