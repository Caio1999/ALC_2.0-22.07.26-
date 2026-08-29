import os
import psycopg2
from neo4j import GraphDatabase
from typing import Tuple

class DBConnection:
    """Gerencia conexões com PostgreSQL e Neo4j."""

    def __init__(self):
        self.postgres_conn = None
        self.neo4j_driver = None

    def connect_postgres(self):
        """Retorna uma conexão PostgreSQL."""
        if self.postgres_conn is None or self.postgres_conn.closed:
            self.postgres_conn = psycopg2.connect(
                dbname=os.getenv("POSTGRES_DB", "alc_core"),
                user=os.getenv("POSTGRES_USER", "alc_admin"),
                password=os.getenv("POSTGRES_PASSWORD", "14725852"),
                host=os.getenv("POSTGRES_HOST", "localhost"),
                port=os.getenv("POSTGRES_PORT", "5432")
            )
        return self.postgres_conn

    def connect_neo4j(self):
        """Retorna um driver Neo4j."""
        if self.neo4j_driver is None:
            uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
            auth = (
                os.getenv("NEO4J_USER", "neo4j"),
                os.getenv("NEO4J_PASSWORD", "14725852"),
            )
            self.neo4j_driver = GraphDatabase.driver(uri, auth=auth)
        return self.neo4j_driver

    def close(self):
        if self.postgres_conn and not self.postgres_conn.closed:
            self.postgres_conn.close()
        if self.neo4j_driver:
            self.neo4j_driver.close()

    def __enter__(self):
        self.connect_postgres()
        self.connect_neo4j()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
