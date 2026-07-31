from app.calculations.heatload import (
    calculate_room_heat_load,
    transmission_heat_loss_w,
    ventilation_heat_loss_w,
)


def test_transmission_heat_loss() -> None:
    result = transmission_heat_loss_w(
        u_value=0.24,
        area_m2=10.0,
        indoor_temperature_c=20.0,
        adjacent_temperature_c=-10.0,
    )
    assert result == 72.0


def test_ventilation_heat_loss() -> None:
    result = ventilation_heat_loss_w(
        air_change_per_h=0.5,
        volume_m3=50.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
    )
    assert result == 255.0


def test_room_heat_load_total() -> None:
    room = {
        "temperature_c": 20.0,
        "volume_m3": 50.0,
    }
    assignments = [
        {
            "u_value": 0.24,
            "area_m2": 10.0,
            "adjacent_temperature_c": -10.0,
        }
    ]

    result = calculate_room_heat_load(
        room=room,
        assignments=assignments,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.5,
    )

    assert result["transmission_w"] == 72.0
    assert result["ventilation_w"] == 255.0
    assert result["total_w"] == 327.0