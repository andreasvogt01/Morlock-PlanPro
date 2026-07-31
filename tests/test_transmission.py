import pytest

from app.calculations.transmission import (
    TransmissionSurface,
    calculate_surface_transmission,
    calculate_total_transmission,
)


def test_surface_transmission_without_thermal_bridge() -> None:
    surface = TransmissionSurface(
        name="Außenwand Nord",
        area_m2=12.40,
        u_value_w_m2k=0.24,
        indoor_temperature_c=20.0,
        adjacent_temperature_c=-12.0,
    )

    result = calculate_surface_transmission(surface)

    assert result.temperature_difference_k == 32.0
    assert result.corrected_u_value_w_m2k == 0.24
    assert result.heat_loss_w == pytest.approx(95.232)


def test_surface_transmission_with_thermal_bridge_allowance() -> None:
    surface = TransmissionSurface(
        name="Außenwand Nord",
        area_m2=12.40,
        u_value_w_m2k=0.24,
        indoor_temperature_c=20.0,
        adjacent_temperature_c=-12.0,
        thermal_bridge_allowance_w_m2k=0.05,
    )

    result = calculate_surface_transmission(surface)

    assert result.corrected_u_value_w_m2k == pytest.approx(0.29)
    assert result.heat_loss_w == pytest.approx(115.072)


def test_no_heat_loss_when_adjacent_is_warmer() -> None:
    surface = TransmissionSurface(
        name="Innenwand",
        area_m2=10.0,
        u_value_w_m2k=1.20,
        indoor_temperature_c=20.0,
        adjacent_temperature_c=22.0,
    )

    result = calculate_surface_transmission(surface)

    assert result.temperature_difference_k == 0.0
    assert result.heat_loss_w == 0.0


def test_total_transmission() -> None:
    surfaces = [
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
            u_value_w_m2k=1.00,
            indoor_temperature_c=20.0,
            adjacent_temperature_c=-10.0,
        ),
    ]

    results, total = calculate_total_transmission(surfaces)

    assert len(results) == 2
    assert total == pytest.approx(162.0)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("area_m2", -1.0),
        ("u_value_w_m2k", -0.1),
        ("thermal_bridge_allowance_w_m2k", -0.01),
    ],
)
def test_invalid_negative_values(field: str, value: float) -> None:
    data = {
        "name": "Testbauteil",
        "area_m2": 10.0,
        "u_value_w_m2k": 0.24,
        "indoor_temperature_c": 20.0,
        "adjacent_temperature_c": -10.0,
        "thermal_bridge_allowance_w_m2k": 0.0,
    }
    data[field] = value

    surface = TransmissionSurface(**data)

    with pytest.raises(ValueError):
        calculate_surface_transmission(surface)
