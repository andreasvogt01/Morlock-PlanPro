from datetime import date
from typing import Any

from app.database.connection import get_connection


class ProjectService:
    @staticmethod
    def create(data: dict[str, Any]) -> int:
        with get_connection() as connection:
            cursor = connection.execute(
                '''
                INSERT INTO projects (
                    project_number, customer, street, postcode, city,
                    editor, created_at, construction_year, heated_area_m2,
                    outdoor_temperature_c, basement,
                    basement_temperature_c, attic, ventilation
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    data["project_number"],
                    data["customer"],
                    data["street"],
                    data["postcode"],
                    data["city"],
                    data["editor"],
                    date.today().isoformat(),
                    data["construction_year"],
                    data["heated_area_m2"],
                    data["outdoor_temperature_c"],
                    data["basement"],
                    data["basement_temperature_c"],
                    data["attic"],
                    data["ventilation"],
                ),
            )
            return int(cursor.lastrowid)

    @staticmethod
    def list_all() -> list[dict[str, Any]]:
        with get_connection() as connection:
            rows = connection.execute(
                '''
                SELECT *
                FROM projects
                ORDER BY created_at DESC, id DESC
                '''
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def get(project_id: int) -> dict[str, Any] | None:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM projects WHERE id = ?",
                (project_id,),
            ).fetchone()
        return dict(row) if row else None
