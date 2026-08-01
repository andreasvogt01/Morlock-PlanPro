from __future__ import annotations

from app.database.connection import get_connection


MATERIAL_SCHEMA_VERSION = 4


def ensure_material_catalog_schema() -> None:
    """Create the material catalog tables if they do not yet exist."""
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS materials (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                thermal_conductivity_w_mk REAL NOT NULL,
                density_kg_m3 REAL,
                specific_heat_capacity_j_kgk REAL,
                manufacturer TEXT NOT NULL DEFAULT '',
                product_name TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                is_active INTEGER NOT NULL DEFAULT 1,
                is_user_defined INTEGER NOT NULL DEFAULT 0,
                UNIQUE(name, manufacturer, product_name)
            );

            CREATE INDEX IF NOT EXISTS idx_materials_category
                ON materials(category);

            CREATE INDEX IF NOT EXISTS idx_materials_active
                ON materials(is_active);
            """
        )
