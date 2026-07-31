from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True, slots=True)
class TransmissionSurface:
    name: str
    area_m2: float
    u_value_w_m2k: float
    indoor_temperature_c: float
    adjacent_temperature_c: float
    thermal_bridge_allowance_w_m2k: float = 0.0

    def validate(self) -> None:
        if not self.name.strip():
            raise ValueError("Die Bauteilbezeichnung darf nicht leer sein.")
        if self.area_m2 < 0:
            raise ValueError("Die Bauteilfläche darf nicht negativ sein.")
        if self.u_value_w_m2k < 0:
            raise ValueError("Der U-Wert darf nicht negativ sein.")
        if self.thermal_bridge_allowance_w_m2k < 0:
            raise ValueError(
                "Der Wärmebrückenzuschlag darf nicht negativ sein."
            )


@dataclass(frozen=True, slots=True)
class TransmissionResult:
    name: str
    area_m2: float
    u_value_w_m2k: float
    thermal_bridge_allowance_w_m2k: float
    corrected_u_value_w_m2k: float
    temperature_difference_k: float
    heat_loss_w: float


def calculate_surface_transmission(
    surface: TransmissionSurface,
) -> TransmissionResult:
    surface.validate()

    corrected_u_value = (
        surface.u_value_w_m2k
        + surface.thermal_bridge_allowance_w_m2k
    )
    temperature_difference = max(
        surface.indoor_temperature_c
        - surface.adjacent_temperature_c,
        0.0,
    )
    heat_loss = (
        surface.area_m2
        * corrected_u_value
        * temperature_difference
    )

    return TransmissionResult(
        name=surface.name,
        area_m2=surface.area_m2,
        u_value_w_m2k=surface.u_value_w_m2k,
        thermal_bridge_allowance_w_m2k=(
            surface.thermal_bridge_allowance_w_m2k
        ),
        corrected_u_value_w_m2k=corrected_u_value,
        temperature_difference_k=temperature_difference,
        heat_loss_w=heat_loss,
    )


def calculate_total_transmission(
    surfaces: Iterable[TransmissionSurface],
) -> tuple[list[TransmissionResult], float]:
    results = [
        calculate_surface_transmission(surface)
        for surface in surfaces
    ]
    total_heat_loss_w = sum(
        result.heat_loss_w
        for result in results
    )
    return results, total_heat_loss_w
