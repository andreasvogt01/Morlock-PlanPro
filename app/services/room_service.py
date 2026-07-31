from typing import Any

from app.database.connection import get_connection


class RoomService:
    @staticmethod
    def list_for_project(project_id: int) -> list[dict[str, Any]]:
        with get_connection() as connection:
            rows = connection.execute(
                '''
                SELECT *
                FROM rooms
                WHERE project_id = ?
                ORDER BY
                    CASE floor
                        WHEN 'Untergeschoss' THEN 1
                        WHEN 'Erdgeschoss' THEN 2
                        WHEN 'Obergeschoss' THEN 3
                        WHEN 'Dachgeschoss' THEN 4
                        ELSE 5
                    END,
                    room_number,
                    room_name
                ''',
                (project_id,),
            ).fetchall()
        return [dict(row) for row in rows]

    @staticmethod
    def create(project_id: int, data: dict[str, Any]) -> int:
        with get_connection() as connection:
            cursor = connection.execute(
                '''
                INSERT INTO rooms (
                    project_id, floor, room_number, room_name,
                    area_m2, volume_m3, temperature_c,
                    heating_load_w, heating_type
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                (
                    project_id,
                    data["floor"],
                    data["room_number"],
                    data["room_name"],
                    data["area_m2"],
                    data["volume_m3"],
                    data["temperature_c"],
                    data["heating_load_w"],
                    data["heating_type"],
                ),
            )
            return int(cursor.lastrowid)

    @staticmethod
    def update(room_id: int, data: dict[str, Any]) -> None:
        with get_connection() as connection:
            connection.execute(
                '''
                UPDATE rooms
                SET floor = ?,
                    room_number = ?,
                    room_name = ?,
                    area_m2 = ?,
                    volume_m3 = ?,
                    temperature_c = ?,
                    heating_load_w = ?,
                    heating_type = ?
                WHERE id = ?
                ''',
                (
                    data["floor"],
                    data["room_number"],
                    data["room_name"],
                    data["area_m2"],
                    data["volume_m3"],
                    data["temperature_c"],
                    data["heating_load_w"],
                    data["heating_type"],
                    room_id,
                ),
            )

    @staticmethod
    def delete(room_id: int) -> None:
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM rooms WHERE id = ?",
                (room_id,),
            )
    @staticmethod
    def update_heating_load(room_id: int, heating_load_w: float) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                UPDATE rooms
                SET heating_load_w = ?
                WHERE id = ?
                """,
                (heating_load_w, room_id),
            )