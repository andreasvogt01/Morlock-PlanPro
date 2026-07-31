import pytest

from app.calculations.ventilation import (
    VentilationInput,
    calculate_ventilation_heat_loss,
)


def test_natural_ventilation_heat_loss() -> None:
    data = VentilationInput(
        room_volume_m3=50.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.5,
    )

    result = calculate_ventilation_heat_loss(data)

    assert result.used_air_change_per_h == 0.5
    assert result.natural_airflow_m3_h == 25.0
    assert result.temperature_difference_k == 30.0
    assert result.natural_heat_loss_w == pytest.approx(255.0)
    assert result.total_heat_loss_w == pytest.approx(255.0)


def test_minimum_air_change_is_used() -> None:
    data = VentilationInput(
        room_volume_m3=40.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.3,
        minimum_air_change_per_h=0.5,
    )

    result = calculate_ventilation_heat_loss(data)

    assert result.used_air_change_per_h == 0.5
    assert result.natural_airflow_m3_h == 20.0
    assert result.total_heat_loss_w == pytest.approx(204.0)


def test_mechanical_ventilation_without_heat_recovery() -> None:
    data = VentilationInput(
        room_volume_m3=0.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.0,
        mechanical_airflow_m3_h=60.0,
    )

    result = calculate_ventilation_heat_loss(data)

    assert result.mechanical_heat_loss_w == pytest.approx(612.0)
    assert result.total_heat_loss_w == pytest.approx(612.0)


def test_mechanical_ventilation_with_heat_recovery() -> None:
    data = VentilationInput(
        room_volume_m3=0.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=-10.0,
        air_change_per_h=0.0,
        mechanical_airflow_m3_h=60.0,
        heat_recovery_efficiency=0.80,
    )

    result = calculate_ventilation_heat_loss(data)

    assert result.effective_mechanical_airflow_m3_h == pytest.approx(12.0)
    assert result.mechanical_heat_loss_w == pytest.approx(122.4)
    assert result.total_heat_loss_w == pytest.approx(122.4)


def test_no_heat_loss_when_outdoor_is_warmer() -> None:
    data = VentilationInput(
        room_volume_m3=50.0,
        indoor_temperature_c=20.0,
        outdoor_temperature_c=22.0,
        air_change_per_h=0.5,
    )

    result = calculate_ventilation_heat_loss(data)

    assert result.temperature_difference_k == 0.0
    assert result.total_heat_loss_w == 0.0


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("room_volume_m3", -1.0),
        ("air_change_per_h", -0.1),
        ("mechanical_airflow_m3_h", -1.0),
        ("minimum_air_change_per_h", -0.1),
        ("heat_recovery_efficiency", -0.1),
        ("heat_recovery_efficiency", 1.1),
    ],
)
def test_invalid_values(field: str, value: float) -> None:
    data = {
        "room_volume_m3": 50.0,
        "indoor_temperature_c": 20.0,
        "outdoor_temperature_c": -10.0,
        "air_change_per_h": 0.5,
        "mechanical_airflow_m3_h": 0.0,
        "heat_recovery_efficiency": 0.0,
        "minimum_air_change_per_h": 0.0,
    }
    data[field] = value

    with pytest.raises(ValueError):
        calculate_ventilation_heat_loss(
            VentilationInput(**data)
        )
