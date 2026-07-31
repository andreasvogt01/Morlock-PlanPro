from __future__ import annotations

from pathlib import Path

ROOT = Path.cwd()

if not (ROOT / "start.py").exists() or not (ROOT / "app").exists():
    raise SystemExit(
        "Bitte dieses Skript im Projektordner neben start.py ausführen."
    )


def write_file(relative_path: str, content: str) -> None:
    path = ROOT / relative_path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8", newline="\n")


write_file(
    "app/calculations/ventilation.py",
    """from __future__ import annotations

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
""",
)

write_file(
    "tests/test_ventilation.py",
    """import pytest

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
""",
)

write_file(
    "docs/LUEFTUNGSWAERMEVERLUSTE.md",
    """# Lüftungswärmeverluste

Das Modul `app/calculations/ventilation.py` berechnet:

```text
Q = 0,34 × V̇ × ΔT
```

Berücksichtigt werden:

- natürlicher Luftwechsel über Raumvolumen und Luftwechselrate
- Mindestluftwechsel
- mechanischer Außenluftvolumenstrom
- Wärmerückgewinnungsgrad
- Innen- und Außentemperatur

Hinweis: Das Modul ist ein eigenständiger Rechenkern. Die vollständige
normative Einbindung in den DIN-EN-12831-Nachweis erfolgt in einem späteren
Schritt.
""",
)

print("Lüftungsmodul v0.7.1 wurde angelegt.")
print("Jetzt ausführen:")
print("  python -m pytest")
