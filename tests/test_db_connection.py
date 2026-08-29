from unittest.mock import Mock

from src.core import db_connection


ENVIRONMENT_KEYS = (
    "POSTGRES_HOST",
    "POSTGRES_PORT",
    "POSTGRES_DB",
    "POSTGRES_USER",
    "POSTGRES_PASSWORD",
    "NEO4J_URI",
    "NEO4J_USER",
    "NEO4J_PASSWORD",
)


def _clear_connection_environment(monkeypatch):
    for key in ENVIRONMENT_KEYS:
        monkeypatch.delenv(key, raising=False)


def test_connection_defaults_preserve_existing_endpoints_and_users(monkeypatch):
    _clear_connection_environment(monkeypatch)
    postgres_connection = Mock(closed=False)
    neo4j_driver = Mock()
    postgres_connect = Mock(return_value=postgres_connection)
    neo4j_connect = Mock(return_value=neo4j_driver)
    monkeypatch.setattr(db_connection.psycopg2, "connect", postgres_connect)
    monkeypatch.setattr(db_connection.GraphDatabase, "driver", neo4j_connect)

    db = db_connection.DBConnection()

    assert db.connect_postgres() is postgres_connection
    assert db.connect_neo4j() is neo4j_driver
    postgres_connect.assert_called_once_with(
        dbname="alc_core",
        user="alc_admin",
        password="14725852",
        host="localhost",
        port="5432",
    )
    neo4j_connect.assert_called_once_with(
        "bolt://localhost:7687", auth=("neo4j", "14725852")
    )


def test_postgres_environment_overrides_are_forwarded_without_connecting(monkeypatch):
    _clear_connection_environment(monkeypatch)
    monkeypatch.setenv("POSTGRES_HOST", "postgres-test")
    monkeypatch.setenv("POSTGRES_PORT", "55432")
    monkeypatch.setenv("POSTGRES_DB", "alc_test")
    monkeypatch.setenv("POSTGRES_USER", "test_user")
    monkeypatch.setenv("POSTGRES_PASSWORD", "test_password")
    postgres_connection = Mock(closed=False)
    postgres_connect = Mock(return_value=postgres_connection)
    monkeypatch.setattr(db_connection.psycopg2, "connect", postgres_connect)

    assert db_connection.DBConnection().connect_postgres() is postgres_connection

    postgres_connect.assert_called_once_with(
        dbname="alc_test",
        user="test_user",
        password="test_password",
        host="postgres-test",
        port="55432",
    )


def test_neo4j_environment_overrides_are_forwarded_without_connecting(monkeypatch):
    _clear_connection_environment(monkeypatch)
    monkeypatch.setenv("NEO4J_URI", "bolt://neo4j-test:17687")
    monkeypatch.setenv("NEO4J_USER", "test_neo4j_user")
    monkeypatch.setenv("NEO4J_PASSWORD", "test_neo4j_password")
    neo4j_driver = Mock()
    neo4j_connect = Mock(return_value=neo4j_driver)
    monkeypatch.setattr(db_connection.GraphDatabase, "driver", neo4j_connect)

    assert db_connection.DBConnection().connect_neo4j() is neo4j_driver

    neo4j_connect.assert_called_once_with(
        "bolt://neo4j-test:17687", auth=("test_neo4j_user", "test_neo4j_password")
    )


def test_context_manager_connects_and_closes_both_clients(monkeypatch):
    _clear_connection_environment(monkeypatch)
    postgres_connection = Mock(closed=False)
    neo4j_driver = Mock()
    postgres_connect = Mock(return_value=postgres_connection)
    neo4j_connect = Mock(return_value=neo4j_driver)
    monkeypatch.setattr(db_connection.psycopg2, "connect", postgres_connect)
    monkeypatch.setattr(db_connection.GraphDatabase, "driver", neo4j_connect)

    with db_connection.DBConnection() as db:
        assert db.postgres_conn is postgres_connection
        assert db.neo4j_driver is neo4j_driver

    postgres_connection.close.assert_called_once_with()
    neo4j_driver.close.assert_called_once_with()
