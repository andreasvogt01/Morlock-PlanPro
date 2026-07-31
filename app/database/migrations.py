import logging

from app.database.connection import get_connection, initialize_database


LOGGER = logging.getLogger(__name__)
CURRENT_SCHEMA_VERSION = 1


def run_migrations() -> None:
    """Initialize the schema and record its version for future upgrades."""
    initialize_database()

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_version (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                version INTEGER NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT OR IGNORE INTO schema_version (id, version)
            VALUES (1, ?)
            """,
            (CURRENT_SCHEMA_VERSION,),
        )

        row = connection.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()

        version = int(row["version"]) if row else 0
        if version > CURRENT_SCHEMA_VERSION:
            raise RuntimeError(
                "Die Datenbank stammt aus einer neueren Programmversion."
            )

        LOGGER.info("Datenbankschema ist aktuell: Version %s", version)