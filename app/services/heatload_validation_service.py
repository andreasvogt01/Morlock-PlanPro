from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.services.component_service import ComponentService
from app.services.room_service import RoomService


@dataclass(frozen=True, slots=True)
class RoomValidationResult:
    room_id: int
    room_name: str
    is_ready: bool
    messages: tuple[str, ...]


class HeatLoadValidationService:
    @staticmethod
    def validate_project(
        project_id: int,
    ) -> list[RoomValidationResult]:
        rooms = RoomService.list_for_project(project_id)
        results: list[RoomValidationResult] = []

        for room in rooms:
            messages: list[str] = []
            room_id = int(room["id"])
            room_name = str(room["room_name"])

            area_m2 = float(room.get("area_m2", 0.0))
            volume_m3 = float(room.get("volume_m3", 0.0))
            temperature_c = float(room.get("temperature_c", 0.0))

            if area_m2 <= 0:
                messages.append("Raumfläche fehlt oder ist ungültig.")

            if volume_m3 <= 0:
                messages.append("Raumvolumen fehlt oder ist ungültig.")

            if temperature_c <= 0:
                messages.append("Raumtemperatur fehlt oder ist ungültig.")

            assignments = ComponentService.list_room_assignments(room_id)

            if not assignments:
                messages.append("Keine Bauteile zugeordnet.")
            else:
                total_component_area = 0.0

                for assignment in assignments:
                    component_name = str(
                        assignment.get("component_name", "Bauteil")
                    )
                    component_area = float(
                        assignment.get("area_m2", 0.0)
                    )
                    u_value = float(
                        assignment.get("u_value", 0.0)
                    )

                    if component_area <= 0:
                        messages.append(
                            f"{component_name}: Fläche fehlt."
                        )

                    if u_value <= 0:
                        messages.append(
                            f"{component_name}: U-Wert fehlt."
                        )

                    total_component_area += max(component_area, 0.0)

                if total_component_area <= 0:
                    messages.append(
                        "Die Summe der Bauteilflächen ist 0 m²."
                    )

            results.append(
                RoomValidationResult(
                    room_id=room_id,
                    room_name=room_name,
                    is_ready=not messages,
                    messages=tuple(messages),
                )
            )

        return results

    @staticmethod
    def get_project_summary(
        validation_results: list[RoomValidationResult],
    ) -> tuple[int, int]:
        ready_count = sum(
            1 for result in validation_results if result.is_ready
        )
        total_count = len(validation_results)
        return ready_count, total_count
