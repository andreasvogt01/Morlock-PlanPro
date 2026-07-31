from typing import Any

from app.database.connection import get_connection


class ComponentService:
    @staticmethod
    def list_for_project(project_id: int) -> list[dict[str, Any]]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT *
                FROM building_components
                WHERE project_id = ?
                ORDER BY component_type, name
                """,
                (project_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def create(project_id: int, data: dict[str, Any]) -> int:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO building_components (
                    project_id, name, component_type, u_value, notes
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    project_id,
                    data["name"],
                    data["component_type"],
                    data["u_value"],
                    data["notes"],
                ),
            )
            return int(cursor.lastrowid)

    @staticmethod
    def update(component_id: int, data: dict[str, Any]) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE building_components
                SET name = ?,
                    component_type = ?,
                    u_value = ?,
                    notes = ?
                WHERE id = ?
                """,
                (
                    data["name"],
                    data["component_type"],
                    data["u_value"],
                    data["notes"],
                    component_id,
                ),
            )

    @staticmethod
    def delete(component_id: int) -> None:
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM building_components WHERE id = ?",
                (component_id,),
            )

    @staticmethod
    def create_standard_components(project_id: int) -> None:
        standards = [
            ("Außenwand", "Außenwand", 0.24, "Projektstandard"),
            ("Fenster Standard", "Fenster", 1.20, "Projektstandard"),
            ("Fenster verbessert", "Fenster", 0.72, "Projektstandard"),
            ("Dachfläche", "Dach", 0.12, "Projektstandard"),
            ("Gaubendach/-wand", "Dach/Gaube", 0.19, "Projektstandard"),
            ("Kellerdecke", "Decke gegen Keller", 0.17, "Keller 15 °C"),
            ("Haustür", "Außentür", 1.80, "Baujahrspezifische Annahme"),
        ]

        with get_connection() as connection:
            existing = connection.execute(
                """
                SELECT COUNT(*) AS count
                FROM building_components
                WHERE project_id = ?
                """,
                (project_id,),
            ).fetchone()

            if int(existing["count"]) > 0:
                return

            connection.executemany(
                """
                INSERT INTO building_components (
                    project_id, name, component_type, u_value, notes
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (project_id, name, component_type, u_value, notes)
                    for name, component_type, u_value, notes in standards
                ],
            )

    @staticmethod
    def list_room_assignments(room_id: int) -> list[dict[str, Any]]:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT
                    rc.*,
                    bc.name AS component_name,
                    bc.component_type,
                    bc.u_value
                FROM room_components rc
                JOIN building_components bc
                    ON bc.id = rc.building_component_id
                WHERE rc.room_id = ?
                ORDER BY bc.component_type, bc.name
                """,
                (room_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def create_room_assignment(
        room_id: int,
        building_component_id: int,
        area_m2: float,
        adjacent_temperature_c: float | None,
        orientation: str,
    ) -> int:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO room_components (
                    room_id,
                    building_component_id,
                    area_m2,
                    adjacent_temperature_c,
                    orientation
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    room_id,
                    building_component_id,
                    area_m2,
                    adjacent_temperature_c,
                    orientation,
                ),
            )
            return int(cursor.lastrowid)

    @staticmethod
    def delete_room_assignment(assignment_id: int) -> None:
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM room_components WHERE id = ?",
                (assignment_id,),
            )