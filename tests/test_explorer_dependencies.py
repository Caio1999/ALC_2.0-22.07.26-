import pytest

from src.explorer.dependencies import open_explorer_service


class FakePostgres:
    def __init__(self, rollback_error=None):
        self.calls = []
        self.rollback_error = rollback_error

    def set_session(self, **kwargs):
        self.calls.append(("set_session", kwargs))

    def rollback(self):
        self.calls.append(("rollback", {}))
        if self.rollback_error:
            raise self.rollback_error


class FakeConnection:
    def __init__(self, postgres, connect_error=None):
        self.postgres = postgres
        self.connect_error = connect_error
        self.calls = []

    def connect_postgres(self):
        self.calls.append("connect_postgres")
        if self.connect_error:
            raise self.connect_error
        return self.postgres

    def connect_neo4j(self):
        raise AssertionError("Neo4j must not be used")

    def close(self):
        self.calls.append("close")


def test_lifecycle_is_fresh_postgres_only_readonly_and_closes_normally():
    instances = []
    def factory():
        item = FakeConnection(FakePostgres())
        instances.append(item)
        return item
    with open_explorer_service(factory) as service:
        assert service._reader.postgres_connection is instances[0].postgres
        assert instances[0].postgres.calls == [("set_session", {"readonly": True, "autocommit": False})]
    with open_explorer_service(factory):
        pass
    assert len(instances) == 2
    assert instances[0].postgres.calls[-1][0] == "rollback"
    assert instances[0].calls == ["connect_postgres", "close"]


def test_lifecycle_rolls_back_and_closes_on_service_error_and_rollback_failure():
    postgres = FakePostgres()
    connection = FakeConnection(postgres)
    with pytest.raises(RuntimeError, match="read failed"):
        with open_explorer_service(lambda: connection):
            raise RuntimeError("read failed")
    assert postgres.calls[-1][0] == "rollback"
    assert connection.calls[-1] == "close"

    rollback_connection = FakeConnection(FakePostgres(rollback_error=RuntimeError("rollback failed")))
    with pytest.raises(RuntimeError, match="rollback failed"):
        with open_explorer_service(lambda: rollback_connection):
            pass
    assert rollback_connection.calls[-1] == "close"


def test_lifecycle_closes_when_connect_or_session_setup_fails():
    connect_connection = FakeConnection(FakePostgres(), connect_error=RuntimeError("connect failed"))
    with pytest.raises(RuntimeError, match="connect failed"):
        with open_explorer_service(lambda: connect_connection):
            pass
    assert connect_connection.calls == ["connect_postgres", "close"]

    postgres = FakePostgres()
    def fail_session(**kwargs):
        raise RuntimeError("session failed")
    postgres.set_session = fail_session
    session_connection = FakeConnection(postgres)
    with pytest.raises(RuntimeError, match="session failed"):
        with open_explorer_service(lambda: session_connection):
            pass
    assert session_connection.calls[-1] == "close"
