from typing import Any

from app.database.connection import get_connection


DEFAULT_PROFILE = {
    "building_type": "Einfamilienhaus",
    "detached": 1,
    "number_of_floors": 2,
    "standard_room_height_m": 2.50,
    "heated_volume_m3": 0.0,
    "design_indoor_temperature_c": 20.0,
    "thermal_bridge_allowance": 0.05,
    "air_change_per_h": 0.50,
    "notes": "",
}


class BuildingService:
    @staticmethod
    def get(project_id: int) -> dict[str, Any]:
        with get_connection() as connection:
            row = connection.execute(
                "SELECT * FROM building_profiles WHERE project_id = ?",
                (project_id,),
            ).fetchone()

        if row:
            return dict(row)

        return {"project_id": project_id, **DEFAULT_PROFILE}

    @staticmethod
    def save(project_id: int, data: dict[str, Any]) -> None:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO building_profiles (
                    project_id, building_type, detached, number_of_floors,
                    standard_room_height_m, heated_volume_m3,
                    design_indoor_temperature_c, thermal_bridge_allowance,
                    air_change_per_h, notes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(project_id) DO UPDATE SET
                    building_type = excluded.building_type,
                    detached = excluded.detached,
                    number_of_floors = excluded.number_of_floors,
                    standard_room_height_m = excluded.standard_room_height_m,
                    heated_volume_m3 = excluded.heated_volume_m3,
                    design_indoor_temperature_c =
                        excluded.design_indoor_temperature_c,
                    thermal_bridge_allowance =
                        excluded.thermal_bridge_allowance,
                    air_change_per_h = excluded.air_change_per_h,
                    notes = excluded.notes
                """,
                (
                    project_id,
                    data["building_type"],
                    1 if data["detached"] else 0,
                    data["number_of_floors"],
                    data["standard_room_height_m"],
                    data["heated_volume_m3"],
                    data["design_indoor_temperature_c"],
                    data["thermal_bridge_allowance"],
                    data["air_change_per_h"],
                    data["notes"],
                ),
            )
