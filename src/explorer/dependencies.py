"""Framework-neutral dependency lifecycle for read-only Explorer requests."""

from collections.abc import Callable, Generator
from contextlib import contextmanager
from typing import Any

from src.core.db_connection import DBConnection
from src.explorer.service import ExplorerReadService
from src.query.core_record_reader import CoreRecordReader


@contextmanager
def open_explorer_service(
    connection_factory: Callable[[], Any] = DBConnection,
) -> Generator[ExplorerReadService, None, None]:
    """Open one PostgreSQL-only, read-only service context per request."""
    connection_manager = connection_factory()
    postgres_connection = None
    try:
        postgres_connection = connection_manager.connect_postgres()
        postgres_connection.set_session(readonly=True, autocommit=False)
        reader = CoreRecordReader(postgres_connection)
        yield ExplorerReadService(reader)
    finally:
        try:
            if postgres_connection is not None:
                postgres_connection.rollback()
        finally:
            connection_manager.close()
