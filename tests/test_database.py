from pathlib import Path

from app.database.connection import DATABASE_PATH, initialize_database
from app.database.migrations import run_migrations


def test_database_initialization() -> None:
    initialize_database()
    assert DATABASE_PATH.parent.exists()
    assert DATABASE_PATH.exists()


def test_migrations_run_without_error() -> None:
    run_migrations()