import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "morlock_planpro.sqlite3"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            '''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_number TEXT NOT NULL UNIQUE,
                customer TEXT NOT NULL,
                street TEXT NOT NULL,
                postcode TEXT NOT NULL,
                city TEXT NOT NULL,
                editor TEXT NOT NULL,
                created_at TEXT NOT NULL,
                construction_year INTEGER NOT NULL,
                heated_area_m2 REAL NOT NULL,
                outdoor_temperature_c REAL NOT NULL,
                basement TEXT NOT NULL,
                basement_temperature_c REAL NOT NULL,
                attic TEXT NOT NULL,
                ventilation TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL,
                floor TEXT NOT NULL,
                room_number TEXT,
                room_name TEXT NOT NULL,
                area_m2 REAL NOT NULL,
                volume_m3 REAL NOT NULL DEFAULT 0,
                temperature_c REAL NOT NULL,
                heating_load_w REAL NOT NULL DEFAULT 0,
                heating_type TEXT NOT NULL,
                FOREIGN KEY(project_id)
                    REFERENCES projects(id)
                    ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS company_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                company_name TEXT NOT NULL,
                contact_name TEXT NOT NULL,
                street TEXT NOT NULL,
                postcode TEXT NOT NULL,
                city TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL,
                website TEXT NOT NULL,
                logo_path TEXT NOT NULL
            );
            '''
        )

        connection.execute(
            '''
            INSERT OR IGNORE INTO company_settings (
                id, company_name, contact_name, street, postcode,
                city, phone, email, website, logo_path
            )
            VALUES (
                1,
                'Morlock Heizungsbau GmbH',
                'Andreas Vogt',
                'Otto-Hahn-Str. 32',
                '75248',
                'Ölbronn-Dürrn',
                '07237-4519880',
                'info@morlock-heizungsbau.de',
                'www.morlock-heizungsbau.de',
                'logos/morlock_logo.png'
            )
            '''
        )
