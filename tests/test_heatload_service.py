from app.services.heatload_service import build_room_input


def test_build_room_input_uses_building_values() -> None:
    room = {
        "room_name": "Wohnzimmer",
        "area_m2": 20.0,
        "volume_m3": 50.0,
        "temperature_c": 20.0,
    }
    assignments = [
        {
            "component_name": "Außenwand",
            "area_m2": 10.0,
            "u_value": 0.24,
            "adjacent_temperature_c": -10.0,
        }
    ]

    result = build_room_input(
        room=room,
        assignments=assignments,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.50,
        thermal_bridge_allowance_w_m2k=0.05,
    )

    assert result.air_change_per_h == 0.50
    assert len(result.surfaces) == 1
    assert (
        result.surfaces[0].thermal_bridge_allowance_w_m2k
        == 0.05
    )


def test_missing_adjacent_temperature_uses_outdoor_temperature() -> None:
    room = {
        "room_name": "Wohnzimmer",
        "area_m2": 20.0,
        "volume_m3": 50.0,
        "temperature_c": 20.0,
    }
    assignments = [
        {
            "component_name": "Fenster",
            "area_m2": 3.0,
            "u_value": 1.0,
            "adjacent_temperature_c": None,
        }
    ]

    result = build_room_input(
        room=room,
        assignments=assignments,
        outdoor_temperature_c=-12.0,
        air_change_per_h=0.50,
        thermal_bridge_allowance_w_m2k=0.0,
    )

    assert result.surfaces[0].adjacent_temperature_c == -12.0
