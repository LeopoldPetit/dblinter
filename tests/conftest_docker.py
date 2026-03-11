"""Test conftest for Docker environment.

This configuration is used when running tests in Docker Compose.
It connects to the PostgreSQL instances provided by docker-compose instead of using testcontainers.
"""

import os
import time

import psycopg2
import pytest


def wait_for_postgres(uri, timeout=30):
    """Wait for PostgreSQL to be ready."""
    start = time.time()
    while time.time() - start < timeout:
        try:
            conn = psycopg2.connect(
                user=uri["user"],
                password=uri["password"],
                host=uri["host"],
                port=uri["port"],
                dbname=uri["dbname"],
                sslmode=uri["sslmode"],
            )
            conn.close()
            return
        except psycopg2.OperationalError:
            time.sleep(1)
    raise RuntimeError("Postgres did not become ready in time")


@pytest.fixture(name="postgres_instance_args", scope="session")
def setup_postgres():
    """PostgreSQL 14 instance using docker-compose service."""
    uri = {
        "user": os.getenv("PGUSER", "postgres"),
        "password": os.getenv("PGPASSWORD", "postgres"),
        "host": os.getenv("PGHOST", "postgres"),
        "port": int(os.getenv("PGPORT", "5432")),
        "dbname": os.getenv("PGDATABASE", "postgres"),
        "sslmode": "disable",
    }
    wait_for_postgres(uri, 30)
    return uri


@pytest.fixture(name="postgres12_instance_args", scope="session")
def setup_postgres_12():
    """PostgreSQL 12 instance using docker-compose service."""
    uri = {
        "user": os.getenv("PG12_USER", "postgres"),
        "password": os.getenv("PG12_PASSWORD", "postgres"),
        "host": os.getenv("PG12_HOST", "postgres-12"),
        "port": int(os.getenv("PG12_PORT", "5432")),
        "dbname": os.getenv("PG12_DATABASE", "postgres"),
        "sslmode": "disable",
    }
    wait_for_postgres(uri, 30)
    return uri


@pytest.fixture(scope="function", autouse=True)
def cleanup_database(request):
    """Clean up database after each test to prevent test pollution.

    This fixture runs automatically for all tests that use postgres databases.
    """
    # Only run cleanup if the test uses a postgres fixture
    uses_pg = "postgres_instance_args" in request.fixturenames
    uses_pg12 = "postgres12_instance_args" in request.fixturenames

    if not uses_pg and not uses_pg12:
        yield
        return

    yield

    # Cleanup after test
    if uses_pg:
        uri = request.getfixturevalue("postgres_instance_args")
        cleanup_pg_database(uri)

    if uses_pg12:
        uri = request.getfixturevalue("postgres12_instance_args")
        cleanup_pg_database(uri)


def cleanup_pg_database(uri):
    """Clean up a PostgreSQL database."""
    try:
        conn = psycopg2.connect(
            user=uri["user"],
            password=uri["password"],
            host=uri["host"],
            port=uri["port"],
            dbname=uri["dbname"],
            sslmode=uri["sslmode"],
            connect_timeout=10,
        )
        conn.autocommit = True
        cur = conn.cursor()

        # Drop all user-created schemas (except public)
        cur.execute(
            """
            SELECT schema_name
            FROM information_schema.schemata
            WHERE schema_name NOT IN ('pg_catalog', 'information_schema', 'public',
                                      'pg_toast', '_timescaledb_catalog', '_timescaledb_config',
                                      '_timescaledb_internal', '_timescaledb_cache', '_timescaledb_functions',
                                      'timescaledb', 'pgaudit')
        """
        )
        schemas = cur.fetchall()
        for (schema,) in schemas:
            cur.execute(f'DROP SCHEMA IF EXISTS "{schema}" CASCADE')

        # Drop all tables in public schema
        cur.execute(
            """
            SELECT tablename
            FROM pg_tables
            WHERE schemaname = 'public'
        """
        )
        tables = cur.fetchall()
        for (table,) in tables:
            cur.execute(f'DROP TABLE IF EXISTS public."{table}" CASCADE')

        # Drop all roles except system roles
        cur.execute(
            """
            SELECT rolname
            FROM pg_roles
            WHERE rolname NOT IN ('postgres', 'pg_monitor', 'pg_read_all_settings',
                                 'pg_read_all_stats', 'pg_stat_scan_tables',
                                 'pg_read_server_files', 'pg_write_server_files',
                                 'pg_execute_server_program', 'pg_signal_backend')
            AND rolname NOT LIKE 'pg_%'
        """
        )
        roles = cur.fetchall()
        for (role,) in roles:
            cur.execute(f'DROP ROLE IF EXISTS "{role}"')

        cur.close()
        conn.close()
    except Exception as e:
        print(f"Warning: Could not cleanup database: {e}")
