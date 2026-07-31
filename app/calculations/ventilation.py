from __future__ import annotations

from dataclasses import dataclass


AIR_HEAT_CAPACITY_FACTOR_WH_M3K = 0.34


@dataclass(frozen=True, slots=True)
class VentilationInput:
    room_volume_m3: float
    indoor_temperature_c: float
    outdoor_temperature_c: float
    air_change_per_h: float
    mechanical_airflow_m3_h: float = 0.0
    heat_recovery_efficiency: float = 0.0
    minimum_air_change_per_h: float = 0.0

    def validate(self) -> None:
        if self.room_volume_m3 < 0:
            raise ValueError("Das Raumvolumen darf nicht negativ sein.")
        if self.air_change_per_h < 0:
            raise ValueError("Der Luftwechsel darf nicht negativ sein.")
        if self.mechanical_airflow_m3_h < 0:
            raise ValueError(
                "Der mechanische Volumenstrom darf nicht negativ sein."
            )
        if not 0.0 <= self.heat_recovery_efficiency <= 1.0:
            raise ValueError(
                "Der Wärmerückgewinnungsgrad muss zwischen 0 und 1 liegen."
            )
        if self.minimum_air_change_per_h < 0:
            raise ValueError(
                "Der Mindestluftwechsel darf nicht negativ sein."
            )


@dataclass(frozen=True, slots=True)
class VentilationResult:
    used_air_change_per_h: float
    natural_airflow_m3_h: float
    mechanical_airflow_m3_h: float
    effective_mechanical_airflow_m3_h: float
    temperature_difference_k: float
    natural_heat_loss_w: float
    mechanical_heat_loss_w: float
    total_heat_loss_w: float


def calculate_ventilation_heat_loss(
    data: VentilationInput,
) -> VentilationResult:
    data.validate()

    used_air_change = max(
        data.air_change_per_h,
        data.minimum_air_change_per_h,
    )
    temperature_difference = max(
        data.indoor_temperature_c
        - data.outdoor_temperature_c,
        0.0,
    )

    natural_airflow = data.room_volume_m3 * used_air_change
    effective_mechanical_airflow = (
        data.mechanical_airflow_m3_h
        * (1.0 - data.heat_recovery_efficiency)
    )

    natural_heat_loss = (
        AIR_HEAT_CAPACITY_FACTOR_WH_M3K
        * natural_airflow
        * temperature_difference
    )
    mechanical_heat_loss = (
        AIR_HEAT_CAPACITY_FACTOR_WH_M3K
        * effective_mechanical_airflow
        * temperature_difference
    )
    total_heat_loss = natural_heat_loss + mechanical_heat_loss

    return VentilationResult(
        used_air_change_per_h=used_air_change,
        natural_airflow_m3_h=natural_airflow,
        mechanical_airflow_m3_h=data.mechanical_airflow_m3_h,
        effective_mechanical_airflow_m3_h=(
            effective_mechanical_airflow
        ),
        temperature_difference_k=temperature_difference,
        natural_heat_loss_w=natural_heat_loss,
        mechanical_heat_loss_w=mechanical_heat_loss,
        total_heat_loss_w=total_heat_loss,
    )
