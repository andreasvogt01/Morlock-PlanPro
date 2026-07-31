from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from app.calculations.transmission import (
    TransmissionResult,
    TransmissionSurface,
    calculate_total_transmission,
)
from app.calculations.ventilation import (
    VentilationInput,
    VentilationResult,
    calculate_ventilation_heat_loss,
)


@dataclass(frozen=True, slots=True)
class RoomHeatLoadInput:
    room_name: str
    area_m2: float
    volume_m3: float
    indoor_temperature_c: float
    outdoor_temperature_c: float
    air_change_per_h: float
    surfaces: tuple[TransmissionSurface, ...]
    mechanical_airflow_m3_h: float = 0.0
    heat_recovery_efficiency: float = 0.0
    minimum_air_change_per_h: float = 0.0

    def validate(self) -> None:
        if not self.room_name.strip():
            raise ValueError("Der Raumname darf nicht leer sein.")
        if self.area_m2 <= 0:
            raise ValueError("Die Raumfläche muss größer als 0 m² sein.")
        if self.volume_m3 < 0:
            raise ValueError("Das Raumvolumen darf nicht negativ sein.")


@dataclass(frozen=True, slots=True)
class RoomHeatLoadResult:
    room_name: str
    area_m2: float
    transmission_results: tuple[TransmissionResult, ...]
    ventilation_result: VentilationResult
    transmission_heat_loss_w: float
    ventilation_heat_loss_w: float
    total_heat_load_w: float
    specific_heat_load_w_m2: float


def calculate_room_heat_load(
    data: RoomHeatLoadInput,
) -> RoomHeatLoadResult:
    data.validate()

    transmission_results, transmission_total = (
        calculate_total_transmission(data.surfaces)
    )

    ventilation_result = calculate_ventilation_heat_loss(
        VentilationInput(
            room_volume_m3=data.volume_m3,
            indoor_temperature_c=data.indoor_temperature_c,
            outdoor_temperature_c=data.outdoor_temperature_c,
            air_change_per_h=data.air_change_per_h,
            mechanical_airflow_m3_h=data.mechanical_airflow_m3_h,
            heat_recovery_efficiency=data.heat_recovery_efficiency,
            minimum_air_change_per_h=data.minimum_air_change_per_h,
        )
    )

    total_heat_load = (
        transmission_total
        + ventilation_result.total_heat_loss_w
    )
    specific_heat_load = total_heat_load / data.area_m2

    return RoomHeatLoadResult(
        room_name=data.room_name,
        area_m2=data.area_m2,
        transmission_results=tuple(transmission_results),
        ventilation_result=ventilation_result,
        transmission_heat_loss_w=transmission_total,
        ventilation_heat_loss_w=(
            ventilation_result.total_heat_loss_w
        ),
        total_heat_load_w=total_heat_load,
        specific_heat_load_w_m2=specific_heat_load,
    )


def calculate_building_heat_load(
    rooms: Iterable[RoomHeatLoadInput],
) -> tuple[list[RoomHeatLoadResult], float]:
    results = [
        calculate_room_heat_load(room)
        for room in rooms
    ]
    total_heat_load_w = sum(
        result.total_heat_load_w
        for result in results
    )
    return results, total_heat_load_w
