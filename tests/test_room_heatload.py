import pytest

from app.calculations.room import (
    RoomHeatLoadInput,
    calculate_building_heat_load,
    calculate_room_heat_load,
)
from app.calculations.transmission import TransmissionSurface


def make_room(
    name: str = "Wohnzimmer",
    area_m2: float = 20.0,
) -> RoomHeatLoadInput:
    return RoomHeatLoadInput(
        room_name=name,
        area_m2=area_m2,
        volume_m3=50.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.5,
        surfaces=(
            TransmissionSurface(
                name="Außenwand",
                area_m2=10.0,
                u_value_w_m2k=0.24,
                indoor_temperature_c=20.0,
                adjacent_temperature_c=-10.0,
            ),
            TransmissionSurface(
                name="Fenster",
                area_m2=3.0,
                u_value_w_m2k=1.0,
                indoor_temperature_c=20.0,
                adjacent_temperature_c=-10.0,
            ),
        ),
    )


def test_room_heat_load_combines_transmission_and_ventilation() -> None:
    result = calculate_room_heat_load(make_room())

    assert result.transmission_heat_loss_w == pytest.approx(162.0)
    assert result.ventilation_heat_loss_w == pytest.approx(255.0)
    assert result.total_heat_load_w == pytest.approx(417.0)
    assert result.specific_heat_load_w_m2 == pytest.approx(20.85)


def test_room_heat_load_contains_component_results() -> None:
    result = calculate_room_heat_load(make_room())

    assert len(result.transmission_results) == 2
    assert result.transmission_results[0].name == "Außenwand"
    assert result.ventilation_result.used_air_change_per_h == 0.5


def test_building_heat_load_sums_all_rooms() -> None:
    rooms = [
        make_room("Wohnzimmer", 20.0),
        make_room("Schlafzimmer", 15.0),
    ]

    results, total = calculate_building_heat_load(rooms)

    assert len(results) == 2
    assert total == pytest.approx(834.0)


@pytest.mark.parametrize(
    ("room_name", "area_m2", "volume_m3"),
    [
        ("", 20.0, 50.0),
        ("Wohnzimmer", 0.0, 50.0),
        ("Wohnzimmer", -1.0, 50.0),
        ("Wohnzimmer", 20.0, -1.0),
    ],
)
def test_invalid_room_data(
    room_name: str,
    area_m2: float,
    volume_m3: float,
) -> None:
    data = make_room(room_name or "Wohnzimmer", area_m2)
    data = RoomHeatLoadInput(
        room_name=room_name,
        area_m2=area_m2,
        volume_m3=volume_m3,
        indoor_temperature_c=data.indoor_temperature_c,
        outdoor_temperature_c=data.outdoor_temperature_c,
        air_change_per_h=data.air_change_per_h,
        surfaces=data.surfaces,
    )

    with pytest.raises(ValueError):
        calculate_room_heat_load(data)
