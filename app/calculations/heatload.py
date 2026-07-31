from typing import Any


AIR_HEAT_CAPACITY_FACTOR = 0.34


def transmission_heat_loss_w(
    u_value: float,
    area_m2: float,
    indoor_temperature_c: float,
    adjacent_temperature_c: float,
) -> float:
    delta_t = max(indoor_temperature_c - adjacent_temperature_c, 0.0)
    return u_value * area_m2 * delta_t


def ventilation_heat_loss_w(
    air_change_per_h: float,
    volume_m3: float,
    indoor_temperature_c: float,
    outdoor_temperature_c: float,
) -> float:
    delta_t = max(indoor_temperature_c - outdoor_temperature_c, 0.0)
    return AIR_HEAT_CAPACITY_FACTOR * air_change_per_h * volume_m3 * delta_t


def calculate_room_heat_load(
    room: dict[str, Any],
    assignments: list[dict[str, Any]],
    outdoor_temperature_c: float,
    air_change_per_h: float = 0.5,
) -> dict[str, float]:
    indoor_temperature_c = float(room["temperature_c"])

    transmission_w = 0.0
    for assignment in assignments:
        adjacent_temperature = assignment["adjacent_temperature_c"]
        if adjacent_temperature is None:
            adjacent_temperature = outdoor_temperature_c

        transmission_w += transmission_heat_loss_w(
            u_value=float(assignment["u_value"]),
            area_m2=float(assignment["area_m2"]),
            indoor_temperature_c=indoor_temperature_c,
            adjacent_temperature_c=float(adjacent_temperature),
        )

    ventilation_w = ventilation_heat_loss_w(
        air_change_per_h=air_change_per_h,
        volume_m3=float(room["volume_m3"]),
        indoor_temperature_c=indoor_temperature_c,
        outdoor_temperature_c=outdoor_temperature_c,
    )

    total_w = transmission_w + ventilation_w

    return {
        "transmission_w": transmission_w,
        "ventilation_w": ventilation_w,
        "total_w": total_w,
    }