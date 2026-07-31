from __future__ import annotations

from typing import Any

from app.calculations.room import (
    RoomHeatLoadInput,
    RoomHeatLoadResult,
    calculate_building_heat_load,
)
from app.calculations.transmission import TransmissionSurface
from app.services.building_service import BuildingService
from app.services.component_service import ComponentService
from app.services.project_service import ProjectService
from app.services.room_service import RoomService


def _surface_from_assignment(
    assignment: dict[str, Any],
    indoor_temperature_c: float,
    outdoor_temperature_c: float,
    thermal_bridge_allowance_w_m2k: float,
) -> TransmissionSurface:
    adjacent_temperature = assignment.get("adjacent_temperature_c")
    if adjacent_temperature is None:
        adjacent_temperature = outdoor_temperature_c

    return TransmissionSurface(
        name=str(assignment["component_name"]),
        area_m2=float(assignment["area_m2"]),
        u_value_w_m2k=float(assignment["u_value"]),
        indoor_temperature_c=indoor_temperature_c,
        adjacent_temperature_c=float(adjacent_temperature),
        thermal_bridge_allowance_w_m2k=(
            thermal_bridge_allowance_w_m2k
        ),
    )


def build_room_input(
    room: dict[str, Any],
    assignments: list[dict[str, Any]],
    outdoor_temperature_c: float,
    air_change_per_h: float,
    thermal_bridge_allowance_w_m2k: float,
) -> RoomHeatLoadInput:
    indoor_temperature_c = float(room["temperature_c"])

    surfaces = tuple(
        _surface_from_assignment(
            assignment=assignment,
            indoor_temperature_c=indoor_temperature_c,
            outdoor_temperature_c=outdoor_temperature_c,
            thermal_bridge_allowance_w_m2k=(
                thermal_bridge_allowance_w_m2k
            ),
        )
        for assignment in assignments
    )

    return RoomHeatLoadInput(
        room_name=str(room["room_name"]),
        area_m2=float(room["area_m2"]),
        volume_m3=float(room["volume_m3"]),
        indoor_temperature_c=indoor_temperature_c,
        outdoor_temperature_c=outdoor_temperature_c,
        air_change_per_h=air_change_per_h,
        surfaces=surfaces,
    )


class HeatLoadService:
    @staticmethod
    def calculate_project(
        project_id: int,
    ) -> tuple[list[RoomHeatLoadResult], float]:
        project = ProjectService.get(project_id)
        if not project:
            raise ValueError("Projekt nicht gefunden.")

        building = BuildingService.get(project_id)
        rooms = RoomService.list_for_project(project_id)

        outdoor_temperature_c = float(
            project["outdoor_temperature_c"]
        )
        air_change_per_h = float(
            building["air_change_per_h"]
        )
        thermal_bridge_allowance = float(
            building["thermal_bridge_allowance"]
        )

        room_inputs: list[RoomHeatLoadInput] = []

        for room in rooms:
            assignments = ComponentService.list_room_assignments(
                int(room["id"])
            )
            room_inputs.append(
                build_room_input(
                    room=room,
                    assignments=assignments,
                    outdoor_temperature_c=outdoor_temperature_c,
                    air_change_per_h=air_change_per_h,
                    thermal_bridge_allowance_w_m2k=(
                        thermal_bridge_allowance
                    ),
                )
            )

        return calculate_building_heat_load(room_inputs)

    @staticmethod
    def save_results(
        rooms: list[dict[str, Any]],
        results: list[RoomHeatLoadResult],
    ) -> None:
        room_ids_by_name: dict[str, list[int]] = {}

        for room in rooms:
            room_ids_by_name.setdefault(
                str(room["room_name"]),
                [],
            ).append(int(room["id"]))

        for result in results:
            room_ids = room_ids_by_name.get(result.room_name, [])
            if not room_ids:
                continue

            room_id = room_ids.pop(0)
            RoomService.update_heating_load(
                room_id=room_id,
                heating_load_w=result.total_heat_load_w,
            )
