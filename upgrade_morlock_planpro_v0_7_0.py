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
    "app/calculations/transmission.py",
    """from __future__ import annotations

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
""",
)

write_file(
    "tests/test_transmission.py",
    """import pytest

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
""",
)

write_file(
    "docs/HEIZLAST_ENGINE.md",
    """# Heizlast-Engine

## Modul 1: Transmission

Das Modul `app/calculations/transmission.py` berechnet den
Transmissionswärmeverlust eines Bauteils nach:

```text
Q = A × (U + ΔU_WB) × ΔT
```

Dabei bedeuten:

- `A`: Bauteilfläche in m²
- `U`: U-Wert in W/(m²K)
- `ΔU_WB`: pauschaler Wärmebrückenzuschlag in W/(m²K)
- `ΔT`: Temperaturdifferenz zwischen Raum und angrenzendem Bereich
- `Q`: Wärmeverlust in W

Das Modul ist unabhängig von der Benutzeroberfläche und wird vollständig
durch automatisierte Tests geprüft.
""",
)

print("Transmissionsmodul v0.7.0 wurde angelegt.")
print("Jetzt ausführen:")
print("  python -m pytest")
