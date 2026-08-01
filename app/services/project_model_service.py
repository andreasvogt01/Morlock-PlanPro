from __future__ import annotations

from typing import Any

from app.models.project_model import (
    BuildingComponentModel,
    BuildingModel,
    ProjectModel,
    RoomModel,
)
from app.services.building_service import BuildingService
from app.services.component_service import ComponentService
from app.services.project_service import ProjectService
from app.services.room_service import RoomService


class ProjectModelService:
    @staticmethod
    def load(project_id: int) -> ProjectModel:
        project_data = ProjectService.get(project_id)
        if not project_data:
            raise ValueError("Projekt nicht gefunden.")

        building_data = BuildingService.get(project_id)
        room_rows = RoomService.list_for_project(project_id)

        building = ProjectModelService._build_building_model(
            project_data=project_data,
            building_data=building_data,
        )

        rooms = [
            ProjectModelService._build_room_model(
                room_row=room_row,
                building=building,
            )
            for room_row in room_rows
        ]

        return ProjectModel(
            id=int(project_data["id"]),
            project_number=str(project_data["project_number"]),
            customer=str(project_data["customer"]),
            street=str(project_data["street"]),
            postcode=str(project_data["postcode"]),
            city=str(project_data["city"]),
            editor=str(project_data["editor"]),
            building=building,
            rooms=rooms,
        )

    @staticmethod
    def _build_building_model(
        project_data: dict[str, Any],
        building_data: dict[str, Any],
    ) -> BuildingModel:
        return BuildingModel(
            building_type=str(
                building_data.get(
                    "building_type",
                    "Einfamilienhaus",
                )
            ),
            construction_year=int(
                project_data["construction_year"]
            ),
            heated_area_m2=float(
                project_data["heated_area_m2"]
            ),
            heated_volume_m3=float(
                building_data.get("heated_volume_m3", 0.0)
            ),
            outdoor_temperature_c=float(
                project_data["outdoor_temperature_c"]
            ),
            standard_indoor_temperature_c=float(
                building_data.get(
                    "design_indoor_temperature_c",
                    20.0,
                )
            ),
            air_change_per_h=float(
                building_data.get("air_change_per_h", 0.50)
            ),
            thermal_bridge_allowance_w_m2k=float(
                building_data.get(
                    "thermal_bridge_allowance",
                    0.05,
                )
            ),
            number_of_floors=int(
                building_data.get("number_of_floors", 2)
            ),
            detached=bool(
                building_data.get("detached", 1)
            ),
            notes=str(building_data.get("notes", "")),
        )

    @staticmethod
    def _build_room_model(
        room_row: dict[str, Any],
        building: BuildingModel,
    ) -> RoomModel:
        room_id = int(room_row["id"])
        assignments = ComponentService.list_room_assignments(
            room_id
        )

        components = [
            ProjectModelService._build_component_model(
                assignment=assignment,
                building=building,
            )
            for assignment in assignments
        ]

        return RoomModel(
            id=room_id,
            floor=str(room_row["floor"]),
            room_number=str(
                room_row.get("room_number") or ""
            ),
            name=str(room_row["room_name"]),
            area_m2=float(room_row["area_m2"]),
            volume_m3=float(room_row["volume_m3"]),
            design_temperature_c=float(
                room_row["temperature_c"]
            ),
            heating_type=str(
                room_row.get("heating_type") or ""
            ),
            heating_load_w=float(
                room_row.get("heating_load_w", 0.0)
            ),
            components=components,
        )

    @staticmethod
    def _build_component_model(
        assignment: dict[str, Any],
        building: BuildingModel,
    ) -> BuildingComponentModel:
        adjacent_temperature = assignment.get(
            "adjacent_temperature_c"
        )

        if adjacent_temperature is None:
            adjacent_temperature = (
                building.outdoor_temperature_c
            )

        return BuildingComponentModel(
            id=int(assignment["id"]),
            name=str(assignment["component_name"]),
            component_type=str(
                assignment["component_type"]
            ),
            area_m2=float(assignment["area_m2"]),
            u_value_w_m2k=float(assignment["u_value"]),
            adjacent_temperature_c=float(
                adjacent_temperature
            ),
            orientation=str(
                assignment.get("orientation") or ""
            ),
            thermal_bridge_allowance_w_m2k=(
                building.thermal_bridge_allowance_w_m2k
            ),
        )
