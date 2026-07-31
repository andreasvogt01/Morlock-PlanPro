import logging

from app.database.connection import get_connection, initialize_database


LOGGER = logging.getLogger(__name__)
CURRENT_SCHEMA_VERSION = 3


def _migration_2(connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS building_components (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            component_type TEXT NOT NULL,
            u_value REAL NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(project_id)
                REFERENCES projects(id)
                ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS room_components (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_id INTEGER NOT NULL,
            building_component_id INTEGER NOT NULL,
            area_m2 REAL NOT NULL,
            adjacent_temperature_c REAL,
            orientation TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(room_id)
                REFERENCES rooms(id)
                ON DELETE CASCADE,
            FOREIGN KEY(building_component_id)
                REFERENCES building_components(id)
                ON DELETE CASCADE
        );
        """
    )


def _migration_3(connection) -> None:
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS building_profiles (
            project_id INTEGER PRIMARY KEY,
            building_type TEXT NOT NULL,
            detached INTEGER NOT NULL DEFAULT 1,
            number_of_floors INTEGER NOT NULL DEFAULT 2,
            standard_room_height_m REAL NOT NULL DEFAULT 2.50,
            heated_volume_m3 REAL NOT NULL DEFAULT 0,
            design_indoor_temperature_c REAL NOT NULL DEFAULT 20.0,
            thermal_bridge_allowance REAL NOT NULL DEFAULT 0.05,
            air_change_per_h REAL NOT NULL DEFAULT 0.50,
            notes TEXT NOT NULL DEFAULT '',
            FOREIGN KEY(project_id)
                REFERENCES projects(id)
                ON DELETE CASCADE
        );
        """
    )


def run_migrations() -> None:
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
            VALUES (1, 1)
            """
        )

        row = connection.execute(
            "SELECT version FROM schema_version WHERE id = 1"
        ).fetchone()
        version = int(row["version"]) if row else 1

        if version > CURRENT_SCHEMA_VERSION:
            raise RuntimeError(
                "Die Datenbank stammt aus einer neueren Programmversion."
            )

        if version < 2:
            _migration_2(connection)
            connection.execute(
                "UPDATE schema_version SET version = 2 WHERE id = 1"
            )
            version = 2

        if version < 3:
            _migration_3(connection)
            connection.execute(
                "UPDATE schema_version SET version = 3 WHERE id = 1"
            )
            version = 3

        LOGGER.info("Datenbankschema ist aktuell: Version %s", version)
